import web.bootstrap
import hashlib
import logging
import os
from io import BytesIO
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response, StreamingResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import markdown
from pydantic import BaseModel, ValidationError

from agentic_framework.agent_dispatcher import AgentDispatcherBase
from document_writer.apps.service import generate_document as generate_blog_post
from document_writer.domain.editor.agent import make_editor_agent
from document_writer.domain.editor.api import AgentEditorRequest
from document_writer.domain.editor.service import edit_document
from document_writer.domain.editor.chunking import split_markdown
from document_writer.apps.title_suggester import suggest_title
from apps.blog.edit_service import apply_policy_edit
from apps.blog.post_revision_writer import PostRevisionWriter
from apps.blog.storage import (
    create_post,
    list_posts,
    read_post_meta,
    read_post_content,
    read_post_intent,
    write_post_content,
    read_revision_metadata,
    read_revision_content,
    apply_blog_update,
    set_post_status,
)
from web.schemas import (
    DocumentGenerateRequest,
    DocumentSaveRequest,
    EditContentRequest,
    BlogEditRequest,
    BlogEditResponse,
    BlogStatusRequest,
    BlogStatusResponse,
    TitleSetRequest,
    TitleSuggestRequest,
)
from web.security import require_admin, security
from web.projects import PROJECTS, TOYS, get_project
from web.tutorials import ESSAYS, SERIES, SHELVES, TUTORIALS
from web.search import Search
from web import seo
from document_writer.domain.intent.types import IntentEnvelope



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(BASE_DIR, "static")
templates_dir = os.path.join(BASE_DIR, "templates")

BLOG_MARKDOWN_EXTENSIONS = ["fenced_code", "tables"]

app = FastAPI()
LISTED = {entry.href: entry for entry in (*TUTORIALS, *ESSAYS)}


# Before the static mount, which would otherwise serve these pages first: the AgentSwarm pages get their
# description and link-preview tags from their listing entry (the files themselves stay as written).
@app.get("/static/agentswarm/{name}.html", response_class=HTMLResponse)
def read_agentswarm_page(name: str):
    path = os.path.join(static_dir, "agentswarm", f"{name}.html")
    if "/" in name or not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Page not found")
    href = f"/static/agentswarm/{name}.html"
    with open(path, encoding="utf-8") as page:
        return HTMLResponse(seo.with_head_tags(page.read(), href, LISTED.get(href)))


app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)
logger = logging.getLogger(__name__)
editor_agent = make_editor_agent()
editor_dispatcher = AgentDispatcherBase()


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _changed_chunk_indices(before: str, after: str) -> list[int]:
    before_chunks = split_markdown(before)
    after_chunks = split_markdown(after)
    max_len = max(len(before_chunks), len(after_chunks))
    changed: list[int] = []
    for index in range(max_len):
        before_text = before_chunks[index].text if index < len(before_chunks) else None
        after_text = after_chunks[index].text if index < len(after_chunks) else None
        if before_text != after_text:
            changed.append(index)
    return changed


async def _parse_blog_edit_request(request: Request) -> BlogEditRequest:
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type.lower():
        payload = await request.json()
    else:
        form = await request.form()
        payload = dict(form)
    try:
        return BlogEditRequest.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors())


class AuthorSetRequest(BaseModel):
    post_id: str
    author: str


@app.on_event("startup")
def validate_generated_dir() -> None:
    web.bootstrap.validate_generated_dir()


@app.get("/", response_class=HTMLResponse)
def read_home(request: Request):
    return templates.TemplateResponse(
        "home.html",
        {"request": request, "projects": PROJECTS, "now_label": NOW_LABEL},
    )


# Shown in the "Right now" strip on the home page. Update when that strip changes.
NOW_LABEL = "November 2026"


@app.get("/work", response_class=HTMLResponse)
def read_work_index(request: Request):
    return templates.TemplateResponse(
        "work_index.html", {"request": request, "projects": PROJECTS}
    )


@app.get("/play", response_class=HTMLResponse)
def read_play(request: Request):
    return templates.TemplateResponse("play.html", {"request": request, "toys": TOYS})


@app.get("/play/mandelbrot", response_class=HTMLResponse)
def read_play_mandelbrot(request: Request):
    return templates.TemplateResponse("play/mandelbrot.html", {"request": request})


@app.get("/work/{slug}", response_class=HTMLResponse)
def read_work_project(request: Request, slug: str):
    project = get_project(slug)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return templates.TemplateResponse(
        f"work/{project.slug}.html",
        {"request": request, "project": project, "projects": PROJECTS},
    )


@app.get("/blog/editor")
def read_editor_entry(
    request: Request,
    creds = Depends(security),
):
    require_admin(creds)
    accept = request.headers.get("accept", "")
    if "application/json" in accept.lower():
        raise HTTPException(status_code=406, detail="Editor renders HTML only")
    posts = list_posts(visibility="editor")
    return templates.TemplateResponse(
        "blog_editor_entry.html",
        {
            "request": request,
            "posts": posts,
            "post_id": None,
        },
    )


@app.post("/blog/status")
def set_blog_status(
    payload: BlogStatusRequest,
    creds = Depends(security),
) -> BlogStatusResponse:
    require_admin(creds)
    try:
        previous_status, new_status = set_post_status(
            payload.post_id,
            payload.target_status,
        )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return BlogStatusResponse(
        post_id=payload.post_id,
        previous_status=previous_status,
        new_status=new_status,
    )


@app.get("/blog/editor/create")
def read_editor_create(
    request: Request,
    creds = Depends(security),
):
    require_admin(creds)
    accept = request.headers.get("accept", "")
    if "application/json" in accept.lower():
        raise HTTPException(status_code=406, detail="Editor renders HTML only")
    return templates.TemplateResponse(
        "blog_editor_create.html",
        {
            "request": request,
            "post_id": None,
        },
    )


@app.get("/blog/editor/{post_id}")
def read_editor_edit(
    request: Request,
    post_id: str,
    creds = Depends(security),
):
    require_admin(creds)
    accept = request.headers.get("accept", "")
    if "application/json" in accept.lower():
        raise HTTPException(status_code=406, detail="Editor renders HTML only")
    try:
        meta = read_post_meta(post_id)
        content = read_post_content(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    try:
        intent = read_post_intent(post_id)
    except FileNotFoundError:
        intent = {}
    revisions = read_revision_metadata(post_id)
    if not isinstance(revisions, list):
        raise HTTPException(status_code=500, detail="Invalid revision metadata")
    last_revision_id = None
    if revisions:
        revision_ids: list[int] = []
        for entry in revisions:
            if not isinstance(entry, dict):
                raise HTTPException(status_code=500, detail="Invalid revision metadata")
            revision_id = entry.get("revision_id")
            if not isinstance(revision_id, int):
                raise HTTPException(status_code=500, detail="Invalid revision metadata")
            revision_ids.append(revision_id)
        last_revision_id = max(revision_ids) if revision_ids else None
    if last_revision_id is not None and not isinstance(last_revision_id, int):
        raise HTTPException(status_code=500, detail="Invalid revision metadata")
    content_html = markdown.markdown(
        content,
        extensions=BLOG_MARKDOWN_EXTENSIONS,
    )
    return templates.TemplateResponse(
        "blog_editor_edit.html",
        {
            "request": request,
            "post_id": post_id,
            "meta": meta,
            "content": content,
            "content_html": content_html,
            "intent": intent,
            "last_revision_id": last_revision_id,
        },
    )


@app.get("/blog/edit/{post_id}")
def redirect_manual_edit_entry(
    post_id: str,
    creds = Depends(security),
) -> RedirectResponse:
    require_admin(creds)
    return RedirectResponse(f"/blog/editor/{post_id}", status_code=307)


@app.get("/blog/edit/{post_id}/manual", response_class=HTMLResponse)
def read_manual_edit(
    request: Request,
    post_id: str,
    creds = Depends(security),
):
    require_admin(creds)
    accept = request.headers.get("accept", "")
    if "application/json" in accept.lower():
        raise HTTPException(status_code=406, detail="Editor renders HTML only")
    try:
        meta = read_post_meta(post_id)
        content = read_post_content(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    return templates.TemplateResponse(
        "blog_editor_manual.html",
        {
            "request": request,
            "post_id": post_id,
            "meta": meta,
            "content": content,
        },
    )


@app.get("/blog/edit/{post_id}/policy", response_class=HTMLResponse)
def read_policy_edit(
    request: Request,
    post_id: str,
    creds = Depends(security),
):
    require_admin(creds)
    accept = request.headers.get("accept", "")
    if "application/json" in accept.lower():
        raise HTTPException(status_code=406, detail="Editor renders HTML only")
    try:
        meta = read_post_meta(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    return templates.TemplateResponse(
        "blog_editor_policy.html",
        {
            "request": request,
            "post_id": post_id,
            "meta": meta,
        },
    )


@app.post("/blog/edit/{post_id}/manual")
async def submit_manual_edit(
    request: Request,
    post_id: str,
    creds = Depends(security),
) -> RedirectResponse:
    require_admin(creds)
    form = await request.form()
    before_content = read_post_content(post_id)
    after_content = form.get("content") or ""
    writer = PostRevisionWriter()
    before_hash = _hash_text(before_content)
    after_hash = _hash_text(after_content)
    revision_id = writer.apply_delta(
        post_id,
        actor={"type": "human", "id": creds.username or "editor"},
        delta_type="content_free_edit",
        delta_payload={
            "changed_chunks": _changed_chunk_indices(before_content, after_content),
            "before_hash": before_hash,
            "after_hash": after_hash,
        },
        new_content=after_content,
    )
    if not isinstance(revision_id, int):
        raise HTTPException(status_code=500, detail="Failed to record revision")
    write_post_content(post_id, after_content)
    return RedirectResponse(f"/blog/editor/{post_id}", status_code=303)




@app.get("/blog/writer")
def redirect_writer():
    return RedirectResponse("/blog/editor", status_code=307)


@app.get("/me")
def read_me(request: Request, view: str = "profile"):
    resume_html = markdown.markdown(
        open(os.path.join(BASE_DIR, "content", "resume.md"), "r", encoding="utf-8").read(),
        extensions=BLOG_MARKDOWN_EXTENSIONS,
    )
    profile_html = markdown.markdown(
        open(os.path.join(BASE_DIR, "content", "profile.md"), "r", encoding="utf-8").read(),
        extensions=BLOG_MARKDOWN_EXTENSIONS,
    )

    return templates.TemplateResponse(
        "me.html",
        {
            "request": request,
            "resume_html": resume_html,
            "profile_html": profile_html,
            "view": "resume" if view == "resume" else "profile",
        },
    )


@app.post("/blog/generate")
def generate_blog_post_route(
    payload: DocumentGenerateRequest,
    creds = Depends(security),
    ) -> dict[str, str | None]:
    require_admin(creds)
    intent = payload.intent
    author = (creds.username or "").strip()
    if not author:
        raise HTTPException(status_code=400, detail="Author must be set via /blog/set-author")
    # content-only authority: writer generates content, metadata remains blog-owned
    post_id, _ = create_post(
        title=None,
        author=author,
        intent=intent.model_dump(),
        content="",
    )
    blog_result = generate_blog_post(
        intent=intent,
        trace=False,
    )
    markdown = blog_result.markdown
    before_content = read_post_content(post_id)
    before_hash = _hash_text(before_content)
    after_hash = _hash_text(markdown)
    writer = PostRevisionWriter()
    revision_id = writer.apply_delta(
        post_id,
        actor={"type": "generator", "id": author},
        delta_type="content_free_edit",
        delta_payload={
            "changed_chunks": _changed_chunk_indices(before_content, markdown),
            "before_hash": before_hash,
            "after_hash": after_hash,
        },
        new_content=markdown,
    )
    revision_recorded = True
    if not isinstance(revision_id, int):
        raise HTTPException(status_code=500, detail="Failed to record revision")
    if not revision_recorded:
        raise HTTPException(status_code=500, detail="Revision required before content write")
    write_post_content(post_id, markdown)
    suggested_title = None
    if isinstance(markdown, str) and markdown.strip():
        suggested_title = suggest_title(markdown)
    return {
        "post_id": post_id,
        "content": markdown,
        "suggested_title": suggested_title,
    }


@app.post("/blog/suggest-title")
def suggest_blog_title_route(
    payload: TitleSuggestRequest,
    creds = Depends(security),
) -> dict[str, str]:
    require_admin(creds)
    title = suggest_title(payload.content)
    return {"suggested_title": title}


@app.post("/blog/create")
async def create_blog_post_route(
    request: Request,
    creds = Depends(security),
) -> RedirectResponse:
    require_admin(creds)
    form = await request.form()
    if "intent" in form:
        logger.warning("Ignoring legacy intent field in form data; intent is built server-side only.")
    document_goal_raw = form.get("document_goal")
    audience_raw = form.get("audience")
    tone_raw = form.get("tone")
    required_sections_raw = form.get("required_sections")
    forbidden_sections_raw = form.get("forbidden_sections")
    must_include_raw = form.get("must_include")
    must_avoid_raw = form.get("must_avoid")
    required_mentions_raw = form.get("required_mentions")
    humor_level_raw = form.get("humor_level")
    formality_raw = form.get("formality")
    narrative_voice_raw = form.get("narrative_voice")

    document_goal = document_goal_raw.strip() if isinstance(document_goal_raw, str) and document_goal_raw.strip() else None
    audience = audience_raw.strip() if isinstance(audience_raw, str) and audience_raw.strip() else None
    tone = tone_raw.strip() if isinstance(tone_raw, str) and tone_raw.strip() else None
    required_sections = (
        [line.strip() for line in required_sections_raw.splitlines() if line.strip()]
        if isinstance(required_sections_raw, str)
        else []
    )
    forbidden_sections = (
        [line.strip() for line in forbidden_sections_raw.splitlines() if line.strip()]
        if isinstance(forbidden_sections_raw, str)
        else []
    )
    must_include = (
        [line.strip() for line in must_include_raw.splitlines() if line.strip()]
        if isinstance(must_include_raw, str)
        else []
    )
    must_avoid = (
        [line.strip() for line in must_avoid_raw.splitlines() if line.strip()]
        if isinstance(must_avoid_raw, str)
        else []
    )
    required_mentions = (
        [line.strip() for line in required_mentions_raw.splitlines() if line.strip()]
        if isinstance(required_mentions_raw, str)
        else []
    )
    humor_level = humor_level_raw.strip() if isinstance(humor_level_raw, str) and humor_level_raw.strip() else None
    formality = formality_raw.strip() if isinstance(formality_raw, str) and formality_raw.strip() else None
    narrative_voice = (
        narrative_voice_raw.strip()
        if isinstance(narrative_voice_raw, str) and narrative_voice_raw.strip()
        else None
    )

    intent_dict = {
        "structural_intent": {
            "document_goal": document_goal,
            "audience": audience,
            "tone": tone,
            "required_sections": required_sections,
            "forbidden_sections": forbidden_sections,
        },
        "semantic_constraints": {
            "must_include": must_include,
            "must_avoid": must_avoid,
            "required_mentions": required_mentions,
        },
        "stylistic_preferences": {
            "humor_level": humor_level,
            "formality": formality,
            "narrative_voice": narrative_voice,
        },
    }
    try:
        intent = IntentEnvelope.model_validate(intent_dict)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    post_id, _ = create_post(
        title=None,
        author=(creds.username or "unknown"),
        intent=intent_dict,
        content="",
    )
    blog_result = generate_blog_post(
        intent=intent,
        trace=False,
    )
    markdown = blog_result.markdown
    before_content = read_post_content(post_id)
    before_hash = _hash_text(before_content)
    after_hash = _hash_text(markdown)
    writer = PostRevisionWriter()
    revision_id = writer.apply_delta(
        post_id,
        actor={"type": "generator", "id": creds.username or "editor"},
        delta_type="content_free_edit",
        delta_payload={
            "changed_chunks": _changed_chunk_indices(before_content, markdown),
            "before_hash": before_hash,
            "after_hash": after_hash,
        },
        new_content=markdown,
    )
    revision_recorded = True
    if not isinstance(revision_id, int):
        raise HTTPException(status_code=500, detail="Failed to record revision")
    if not revision_recorded:
        raise HTTPException(status_code=500, detail="Revision required before content write")
    write_post_content(post_id, markdown)
    return RedirectResponse(f"/blog/editor?post_id={post_id}", status_code=303)


@app.post("/blog/set-title")
def set_blog_title_route(
    payload: TitleSetRequest,
    creds = Depends(security),
) -> dict[str, str]:
    require_admin(creds)
    # UI state is non-authoritative; metadata mutations are revision-led only.
    try:
        read_post_meta(payload.post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    writer = PostRevisionWriter()
    new_title = (payload.title or "").strip()
    if not new_title:
        reason = "Title must be a non-empty string"
        writer.apply_delta(
            payload.post_id,
            actor={"type": "human", "id": creds.username or "editor"},
            delta_type="title_changed",
            delta_payload={"new_title": new_title},
            reason=reason,
            status="rejected",
        )
        raise HTTPException(status_code=400, detail={"rejection_reason": reason})
    writer.apply_delta(
        payload.post_id,
        actor={"type": "human", "id": creds.username or "editor"},
        delta_type="title_changed",
        delta_payload={"new_title": new_title},
    )
    return {"post_id": payload.post_id, "title": new_title}


@app.post("/blog/set-author")
def set_blog_author_route(
    payload: AuthorSetRequest,
    creds = Depends(security),
) -> dict[str, str]:
    require_admin(creds)
    # UI state is non-authoritative; metadata mutations are revision-led only.
    try:
        read_post_meta(payload.post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    writer = PostRevisionWriter()
    writer.apply_delta(
        payload.post_id,
        actor={"type": "human", "id": creds.username or "editor"},
        delta_type="author_changed",
        delta_payload={"new_author": payload.author},
    )
    return {"post_id": payload.post_id, "author": payload.author}


@app.post("/blog/edit-content")
def edit_blog_content_route(
    payload: EditContentRequest,
    creds = Depends(security),
) -> RedirectResponse:
    require_admin(creds)
    # UI state is non-authoritative; content mutations are revision-led only.
    try:
        before_content = read_post_content(payload.post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    try:
        intent = read_post_intent(payload.post_id)
    except FileNotFoundError:
        intent = {}
    writer = PostRevisionWriter()
    before_hash = _hash_text(before_content)
    try:
        response = edit_document(
            AgentEditorRequest(
                document=payload.content,
                intent=intent,
            ),
            dispatcher=editor_dispatcher,
            editor_agent=editor_agent,
        )
    except ValueError as exc:
        writer.apply_delta(
            payload.post_id,
            actor={"type": "human", "id": creds.username or "editor"},
            delta_type="content_free_edit",
            delta_payload={
                "changed_chunks": _changed_chunk_indices(before_content, payload.content),
                "before_hash": before_hash,
                "after_hash": _hash_text(payload.content),
            },
            new_content=payload.content,
            reason=str(exc),
            status="rejected",
        )
        raise HTTPException(status_code=400, detail={"rejection_reason": str(exc)})
    except Exception as exc:
        writer.apply_delta(
            payload.post_id,
            actor={"type": "human", "id": creds.username or "editor"},
            delta_type="content_free_edit",
            delta_payload={
                "changed_chunks": _changed_chunk_indices(before_content, payload.content),
                "before_hash": before_hash,
                "after_hash": _hash_text(payload.content),
            },
            new_content=payload.content,
            reason=str(exc),
            status="rejected",
        )
        raise HTTPException(status_code=500, detail="Edit failed")
    if response.edited_document == before_content:
        writer.apply_delta(
            payload.post_id,
            actor={"type": "human", "id": creds.username or "editor"},
            delta_type="content_free_edit",
            delta_payload={
                "changed_chunks": [],
                "before_hash": before_hash,
                "after_hash": before_hash,
            },
            new_content=before_content,
            reason="No content changes",
            status="rejected",
        )
        return {
            "post_id": payload.post_id,
            "content": response.edited_document,
            "rejection_reason": "No content changes",
        }
    revision_id = writer.apply_delta(
        payload.post_id,
        actor={"type": "human", "id": creds.username or "editor"},
        delta_type="content_free_edit",
        delta_payload={
            "changed_chunks": _changed_chunk_indices(before_content, response.edited_document),
            "before_hash": before_hash,
            "after_hash": _hash_text(response.edited_document),
        },
        new_content=response.edited_document,
    )
    revision_recorded = True
    if not isinstance(revision_id, int):
        raise HTTPException(status_code=500, detail="Failed to record revision")
    if not revision_recorded:
        raise HTTPException(status_code=500, detail="Revision required before content write")
    write_post_content(payload.post_id, response.edited_document)
    return RedirectResponse(url=f"/blog/editor/{payload.post_id}", status_code=303)


@app.post("/blog/edit")
async def edit_blog_post_route(
    request: Request,
    creds = Depends(security),
) -> RedirectResponse:
    require_admin(creds)
    payload = await _parse_blog_edit_request(request)
    # UI state is non-authoritative; policy edits are revision-led only.
    try:
        meta = read_post_meta(payload.post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    if meta.status != "draft":
        raise HTTPException(status_code=409, detail="Post is not draft")
    if payload.policy_text is not None:
        policy_text = payload.policy_text
    else:
        policies_dir = os.path.join(BASE_DIR, "apps", "blog", "policies")
        policy_path = os.path.join(policies_dir, f"{payload.policy_id}.txt")
        if not os.path.exists(policy_path):
            raise HTTPException(status_code=400, detail="Policy not found")
        with open(policy_path, "r", encoding="utf-8") as handle:
            policy_text = handle.read()
    if not policy_text.strip():
        raise HTTPException(status_code=400, detail="Policy text must be non-empty")
    apply_policy_edit(
        payload.post_id,
        policy_text,
        actor_id=payload.policy_id or "inline",
    )
    return RedirectResponse(url=f"/blog/editor/{payload.post_id}", status_code=303)


@app.post("/blog/{post_id}/revisions/{source_revision_id}/copy")
def copy_blog_revision(
    post_id: str,
    source_revision_id: int,
    creds = Depends(security),
) -> dict[str, int]:
    require_admin(creds)
    try:
        read_post_meta(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    revisions = read_revision_metadata(post_id)
    if not isinstance(revisions, list):
        raise HTTPException(status_code=500, detail="Invalid revisions")
    revision_ids: list[int] = []
    for entry in revisions:
        if not isinstance(entry, dict):
            raise HTTPException(status_code=500, detail="Invalid revision entry")
        revision_id = entry.get("revision_id")
        if not isinstance(revision_id, int):
            raise HTTPException(status_code=500, detail="Invalid revision id")
        revision_ids.append(revision_id)
    if not revision_ids or source_revision_id not in revision_ids:
        raise HTTPException(status_code=404, detail="Revision not found")

    try:
        source_content = read_revision_content(post_id, source_revision_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Revision content not found")

    current_content = read_post_content(post_id)
    delta_payload = {
        "reverted_to_revision_id": source_revision_id,
        "before_hash": _hash_text(current_content),
        "after_hash": _hash_text(source_content),
    }
    actor_id = getattr(creds, "username", None) or "editor"
    result = apply_blog_update(
        post_id=post_id,
        new_content=source_content,
        delta_type="revert",
        source="manual",
        parent_revision_id=None,
        delta_payload=delta_payload,
        actor={"type": "human", "id": actor_id},
        status="applied",
        reason=None,
        meta_updates=None,
    )
    write_post_content(post_id, source_content)
    return {"revision_id": result.revision_id}


@app.get("/blog/{post_id}/revisions/{revision_id}")
def read_blog_revision(
    post_id: str,
    revision_id: int,
    creds = Depends(security),
) -> dict[str, object]:
    require_admin(creds)
    try:
        read_post_meta(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    revisions = read_revision_metadata(post_id)
    if not isinstance(revisions, list):
        raise HTTPException(status_code=500, detail="Invalid revisions")
    revision_entry = None
    for entry in revisions:
        if not isinstance(entry, dict):
            raise HTTPException(status_code=500, detail="Invalid revision entry")
        entry_id = entry.get("revision_id")
        if not isinstance(entry_id, int):
            raise HTTPException(status_code=500, detail="Invalid revision id")
        if entry_id == revision_id:
            revision_entry = entry
            break
    if revision_entry is None:
        raise HTTPException(status_code=404, detail="Revision not found")
    try:
        content = read_revision_content(post_id, revision_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Revision content not found")
    return {
        "revision_id": revision_id,
        "content": content,
        "delta_type": revision_entry.get("delta_type"),
        "delta_payload": revision_entry.get("delta_payload"),
        "timestamp": revision_entry.get("timestamp"),
    }


@app.get("/blog/revisions")
def list_blog_revisions(
    post_id: str,
    creds = Depends(security),
) -> list[dict[str, object]]:
    require_admin(creds)
    try:
        read_post_meta(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    revisions = read_revision_metadata(post_id)
    if not isinstance(revisions, list):
        raise HTTPException(status_code=500, detail="Invalid revisions")
    summaries: list[dict[str, object]] = []
    for entry in revisions:
        if not isinstance(entry, dict):
            raise HTTPException(status_code=500, detail="Invalid revision entry")
        summary: dict[str, object] = {
            "revision_id": entry.get("revision_id"),
            "actor": entry.get("actor"),
            "delta_type": entry.get("delta_type"),
            "status": entry.get("status"),
        }
        if "reason" in entry:
            summary["reason"] = entry.get("reason")
        summaries.append(summary)
    summaries.sort(key=lambda item: item.get("revision_id") or 0)
    return summaries


@app.get("/blog/{post_id}/revisions")
def list_blog_revisions_for_post(
    post_id: str,
    creds = Depends(security),
) -> list[dict[str, object]]:
    require_admin(creds)
    try:
        read_post_meta(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    revisions = read_revision_metadata(post_id)
    if not isinstance(revisions, list):
        raise HTTPException(status_code=500, detail="Invalid revisions")
    summaries: list[dict[str, object]] = []
    for entry in revisions:
        if not isinstance(entry, dict):
            raise HTTPException(status_code=500, detail="Invalid revision entry")
        revision_id = entry.get("revision_id")
        if not isinstance(revision_id, int):
            raise HTTPException(status_code=500, detail="Invalid revision id")
        summary: dict[str, object] = {
            "revision_id": revision_id,
            "parent_revision_id": entry.get("parent_revision_id"),
            "timestamp": entry.get("timestamp"),
            "delta_type": entry.get("delta_type"),
        }
        if "delta_payload" in entry and entry.get("delta_payload") is not None:
            summary["delta_payload"] = entry.get("delta_payload")
        if "actor" in entry and entry.get("actor") is not None:
            summary["actor"] = entry.get("actor")
        if "author" in entry and entry.get("author") is not None:
            summary["author"] = entry.get("author")
        summaries.append(summary)
    summaries.sort(key=lambda item: item["revision_id"])
    return summaries


@app.post("/document/save")
def save_document(payload: DocumentSaveRequest):
    filename = (payload.filename or "article.md").strip() or "article.md"
    buffer = BytesIO(payload.markdown.encode("utf-8"))
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(buffer, media_type="text/markdown", headers=headers)


@app.get("/blog", response_class=HTMLResponse)
async def get_blog_index(request: Request, format: str = "html"):
    posts = list_posts(visibility="public")
    if format == "html":
        return templates.TemplateResponse(
            "blog_index.html",
            {
                "request": request,
                "posts": posts,
                "essays": ESSAYS,
                "series": SERIES,
                "shelves": SHELVES,
                "include_drafts": False,
            },
        )
    result = [
        {
            "post_id": p.post_id,
            "title": p.title,
            "author": p.author,
            "created_at": p.created_at,
        }
        for p in posts
    ]
    return result


SEARCH = Search.site()


@app.get("/search", response_class=HTMLResponse)
def search(request: Request, q: str = "", format: str = "html"):
    """Search the site's writing by passage (web/search.py). Synchronous, so FastAPI runs it in a thread: the first
    search builds the index."""
    if not q.strip() and format != "json":
        return RedirectResponse("/blog", status_code=303)  # an emptied search box: back to the whole list
    hits = SEARCH.find(q[:200])
    if format == "json":
        return JSONResponse([
            {
                "title": h.passage.document.title,
                "kind": h.passage.document.kind,
                "section": h.passage.section,
                "link": h.passage.link,
                "text": h.passage.text,
            }
            for h in hits
        ])
    return templates.TemplateResponse(
        "search.html",
        {"request": request, "query": q, "hits": hits, "semantic": SEARCH.semantic, "include_drafts": False},
    )


@app.get("/blog/{post_id}", response_class=HTMLResponse)
async def get_blog_post(request: Request, post_id: str, format: str = "html"):
    try:
        meta = read_post_meta(post_id)
        if meta.status != "published":
            raise HTTPException(status_code=404, detail="Post not found")
        content = read_post_content(post_id)
        intent = read_post_intent(post_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Post not found")
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    if format == "html":
        content_html = markdown.markdown(
            content,
            extensions=BLOG_MARKDOWN_EXTENSIONS,
        )
        return templates.TemplateResponse(
            "blog_post.html",
            {
                "request": request,
                "meta": meta,
                "description": seo.excerpt(content),
                "content_html": content_html,
                "intent": intent,
                "include_drafts": False,
            },
        )

    return {
        "post_id": meta.post_id,
        "title": meta.title,
        "author": meta.author,
        "created_at": meta.created_at,
        "status": meta.status,
        "content": content,
        "intent": intent,
    }

@app.get("/architecture", response_class=HTMLResponse)
def read_architecture(request: Request):
    return templates.TemplateResponse(
        "architecture.html",
        {"request": request},
    )

@app.get("/architecture/authority", response_class=HTMLResponse)
def read_authority(request: Request):
    return templates.TemplateResponse(
        "authority.html",
        {"request": request},
    )

@app.get("/architecture/trace", response_class=HTMLResponse)
def read_trace(request: Request):
    return templates.TemplateResponse(
        "trace.html",
        {"request": request},
    )

@app.get("/architecture/dogma", response_class=HTMLResponse)
def read_dogma(request: Request):
    return templates.TemplateResponse(
        "dogma.html",
        {"request": request},
    )


@app.get("/robots.txt", response_class=PlainTextResponse)
def read_robots():
    return seo.robots()


@app.get("/sitemap.xml")
def read_sitemap():
    pages: list[tuple[str, str | None]] = [("/", None), ("/work", None), ("/blog", None), ("/play", None), ("/play/mandelbrot", None), ("/me", None)]
    pages += [(f"/work/{project.slug}", None) for project in PROJECTS]
    pages += [(entry.href, entry.date) for entry in (*TUTORIALS, *ESSAYS)]
    pages += [(f"/blog/{post.post_id}", seo.day(post.created_at)) for post in list_posts(visibility="public")]
    return Response(seo.sitemap(pages), media_type="application/xml")
