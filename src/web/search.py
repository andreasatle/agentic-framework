"""Search over everything written on the site: the public blog posts, the AgentSwarm documents and the essays.

Hybrid retrieval, the way AgentSwarm searches a document's sources: keywords (SQLite FTS5, ranked by BM25) and,
when an embedding model is configured, meaning (cosine similarity of small sentence embeddings), merged by
reciprocal rank fusion. A result is a passage (one paragraph or list item) with its document, its section, and a
link that scrolls to it (a text fragment, `#:~:text=`, so the pages themselves stay as written).

The index lives in memory and is built on the first search; it is built again when a blog post is published or
changed (the listings of documents and essays change only with a deploy, which restarts the app). Embeddings are
optional, because they need a model on the server: set AGENTIC_SEARCH_EMBEDDER=fastembed (and install the
`search` extra) to turn them on. They are computed in the background and cached on disk by the passage's text,
so a restart re-embeds nothing; until they are ready, search is by keywords alone.
"""

from __future__ import annotations

import hashlib
import html
import logging
import os
import re
import sqlite3
import threading
import urllib.parse
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Iterable, Protocol, Sequence

import markdown

from web.tutorials import ESSAYS, STATIC, TUTORIALS, Tutorial

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Document:
    """One thing a reader can open: a page, with the passages a search can find in it."""

    href: str
    title: str
    kind: str  # "AgentSwarm", "Essay" or "Blog"
    date: str


@dataclass(frozen=True)
class Passage:
    document: Document
    section: str
    text: str

    @property
    def key(self) -> str:
        """The passage's text, hashed: what an embedding is cached by."""
        return hashlib.sha256(self.text.encode()).hexdigest()

    @property
    def link(self) -> str:
        """The document, scrolled to this passage where the browser supports text fragments (it opens at the top
        where it doesn't). The fragment is the passage's first words, which are unique enough on one page."""
        words = self.text.split()[:8]
        quoted = urllib.parse.quote(" ".join(words), safe="").replace("-", "%2D")
        return f"{self.document.href}#:~:text={quoted}"


@dataclass(frozen=True)
class Hit:
    passage: Passage
    excerpt: str
    score: float


class PassageReader(HTMLParser):
    """The readable paragraphs of an HTML page, each with the heading it stands under.

    Paragraphs, list items and quotes are passages; math, code, scripts, navigation and footers are left out
    (their text matches badly and reads worse in a result)."""

    BLOCKS = {"p", "li", "blockquote", "dd", "td"}
    HEADINGS = {"h2", "h3", "h4"}
    SKIPPED = {"script", "style", "math", "pre", "code", "nav", "footer", "header", "figure", "svg", "head"}
    # The reference list and the footnote marks (numbers in the text, back-links in the list): a source's
    # title matching a query is not the page saying something about it.
    SKIPPED_CLASSES = {"footnote", "footnotes", "footnote-ref", "footnote-backref"}
    SKIPPED_SECTIONS = {"references", "sources", "bibliography", "works cited"}
    TEX = re.compile(r"\$\$.*?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|\$[^$\s][^$]*?\$", re.S)  # math the page typesets in the browser
    SHORTEST = 8  # words: shorter blocks are captions, labels and table cells

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.passages: list[tuple[str, str]] = []
        self.section = ""
        self.skipped: str | None = None  # the tag of the element being left out, and how deep in it we are
        self.skipping = 0
        self.heading: list[str] | None = None
        self.block: list[str] | None = None
        self.depth = 0

    @classmethod
    def read(cls, page: str) -> list[tuple[str, str]]:
        reader = cls()
        reader.feed(page)
        reader.close()
        return reader.passages

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.skipped is not None:
            self.skipping += tag == self.skipped
            return
        classes = set((dict(attrs).get("class") or "").split())
        if tag in self.SKIPPED or classes & self.SKIPPED_CLASSES:
            self.skipped, self.skipping = tag, 1
        elif tag in self.HEADINGS:
            self.heading = []
        elif tag in self.BLOCKS:
            if self.block is None:
                self.block = []
            self.depth += 1

    def handle_endtag(self, tag: str) -> None:
        if self.skipped is not None:
            self.skipping -= tag == self.skipped
            if self.skipping == 0:
                self.skipped = None
        elif tag in self.HEADINGS and self.heading is not None:
            self.section = self.joined(self.heading)
            self.heading = None
        elif tag in self.BLOCKS and self.block is not None:
            self.depth -= 1
            if self.depth == 0:
                text = " ".join(self.TEX.sub(" ", "".join(self.block)).split())
                listed = self.section.lower().strip(" :") in self.SKIPPED_SECTIONS
                if len(text.split()) >= self.SHORTEST and not listed:
                    self.passages.append((self.section, text))
                self.block = None

    def handle_data(self, data: str) -> None:
        if self.skipped is not None:
            return
        if self.heading is not None:
            self.heading.append(data)
        elif self.block is not None:
            self.block.append(data)

    @staticmethod
    def joined(parts: list[str]) -> str:
        return " ".join("".join(parts).split())


class Library:
    """Everything the site has written, read into passages."""

    def __init__(
        self,
        listed: Sequence[tuple[Tutorial, str]],
        posts: Callable[[], Iterable[tuple[Document, str]]],
        static: Path = STATIC,
    ) -> None:
        self.listed = listed
        self.posts = posts
        self.static = static

    @classmethod
    def site(cls) -> Library:
        from apps.blog.storage import list_posts, read_post_content

        def posts() -> Iterable[tuple[Document, str]]:
            for meta in list_posts(visibility="public"):
                if meta.status != "published":
                    continue
                try:
                    content = read_post_content(meta.post_id)
                except (FileNotFoundError, ValueError):
                    continue
                document = Document(
                    href=f"/blog/{meta.post_id}",
                    title=meta.title or "Untitled",
                    kind="Blog",
                    date=str(meta.created_at)[:10],
                )
                yield document, markdown.markdown(content, extensions=["fenced_code", "tables"])

        listed = [(entry, "AgentSwarm") for entry in TUTORIALS] + [(entry, "Essay") for entry in ESSAYS]
        return cls(listed, posts)

    def passages(self) -> list[Passage]:
        found: list[Passage] = []
        for entry, kind in self.listed:
            page = self.static / entry.href.removeprefix("/static/")
            if page.suffix != ".html" or not page.is_file():
                continue
            document = Document(href=entry.href, title=entry.title, kind=kind, date=entry.date)
            found += self.read(document, page.read_text(errors="replace"))
        for document, page in self.posts():
            found += self.read(document, page)
        return found

    @staticmethod
    def read(document: Document, page: str) -> list[Passage]:
        return [Passage(document, section, text) for section, text in PassageReader.read(page)]


class Embedder(Protocol):
    name: str

    def documents(self, texts: list[str]) -> list[list[float]]: ...

    def query(self, text: str) -> list[float]: ...


class FastEmbedder:
    """A small English sentence model (BGE small, 384 dimensions) run on the CPU by fastembed (ONNX, no torch).
    It is downloaded on first use and needs a few hundred megabytes of memory."""

    def __init__(self, model: str = "BAAI/bge-small-en-v1.5") -> None:
        from fastembed import TextEmbedding

        self.name = model
        self.model = TextEmbedding(model)

    def documents(self, texts: list[str]) -> list[list[float]]:
        # Eight at a time: 32 peaked at 1.6 GB of memory, 8 at 0.6 GB, and was as fast.
        return [vector.tolist() for vector in self.model.embed(texts, batch_size=8)]

    def query(self, text: str) -> list[float]:
        return next(iter(self.model.query_embed(text))).tolist()


class EmbeddingCache:
    """Embeddings kept on disk by model and passage text, so the same passage is embedded once."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("create table if not exists vectors (model text, key text, vector blob, primary key (model, key))")
        self.lock = threading.Lock()

    def get(self, model: str, keys: list[str]) -> dict[str, bytes]:
        with self.lock:
            found: dict[str, bytes] = {}
            for start in range(0, len(keys), 500):
                chunk = keys[start : start + 500]
                marks = ",".join("?" * len(chunk))
                rows = self.db.execute(
                    f"select key, vector from vectors where model = ? and key in ({marks})", (model, *chunk)
                )
                found.update(dict(rows.fetchall()))
            return found

    def put(self, model: str, vectors: dict[str, bytes]) -> None:
        with self.lock:
            self.db.executemany(
                "insert or replace into vectors values (?, ?, ?)", [(model, k, v) for k, v in vectors.items()]
            )
            self.db.commit()


@dataclass
class Index:
    """One build of the search index: the passages, their keyword index, and (once ready) their vectors."""

    passages: list[Passage]
    keywords: sqlite3.Connection = field(init=False)
    vectors: object | None = None  # a numpy matrix, one unit row per passage, when the embeddings are ready

    FUSION = 60  # reciprocal rank fusion's constant, as in the paper and AgentSwarm

    def __post_init__(self) -> None:
        self.keywords = sqlite3.connect(":memory:", check_same_thread=False)
        self.keywords.execute("create virtual table passages using fts5(title, section, text, tokenize='porter')")
        self.keywords.executemany(
            "insert into passages (rowid, title, section, text) values (?, ?, ?, ?)",
            [(i, p.document.title, p.section, p.text) for i, p in enumerate(self.passages)],
        )
        self.lock = threading.Lock()

    # Question words and other words nearly every passage has: kept, they rank a passage for saying "what" and
    # "good" (I. J. Good, in one test) over one about the query's subject.
    STOPWORDS = frozenset(
        """a about all also an and any are as at be been but by can could did do does doing for from good had has
        have how i if in into is it its me more most my no not of on or our so some such than that the their them
        then there these they this those to too use used uses using very was we were what when where which who
        why will with would you your""".split()
    )

    @classmethod
    def terms(cls, query: str) -> list[str]:
        words = re.findall(r"\w+", query.lower())
        kept = [word for word in words if word not in cls.STOPWORDS]
        return kept or words

    def by_keywords(self, query: str, limit: int) -> list[int]:
        """Passages ranked in tiers: the whole query as a phrase, then its words close together, then all of them
        anywhere, then some of them. A phrase in double quotes must appear as it is written."""
        phrases = [" ".join(re.findall(r"\w+", quoted.lower())) for quoted in re.findall(r'"([^"]+)"', query)]
        phrases = [phrase for phrase in phrases if phrase]
        if phrases:
            tiers = [" AND ".join(f'"{phrase}"' for phrase in phrases)]
        else:
            terms = self.terms(query)
            if not terms:
                return []
            quoted = [f'"{term}"' for term in terms]
            whole = " ".join(re.findall(r"\w+", query.lower()))
            tiers = [f'"{whole}"', f"NEAR({' '.join(quoted)}, 10)", " AND ".join(quoted), " OR ".join(quoted)]
        found: list[int] = []
        with self.lock:
            for match in dict.fromkeys(tiers):
                rows = self.keywords.execute(
                    "select rowid from passages where passages match ? order by bm25(passages, 2.0, 1.5, 1.0) limit ?",
                    (match, limit),
                ).fetchall()
                found += [row[0] for row in rows if row[0] not in found]
        return found[:limit]

    def by_meaning(self, vector: list[float], limit: int) -> list[int]:
        import numpy as np

        if self.vectors is None:
            return []
        query = np.asarray(vector, dtype=np.float32)
        query /= np.linalg.norm(query) or 1.0
        scores = self.vectors @ query  # type: ignore[operator]
        return [int(i) for i in np.argsort(-scores)[:limit]]

    def fused(self, rankings: list[list[int]], limit: int) -> list[tuple[int, float]]:
        scores: dict[int, float] = {}
        for ranking in rankings:
            for rank, row in enumerate(ranking):
                scores[row] = scores.get(row, 0.0) + 1.0 / (self.FUSION + rank + 1)
        return sorted(scores.items(), key=lambda item: -item[1])[:limit]


class Search:
    """The site's search: an index built from the library, rebuilt when the blog changes."""

    def __init__(
        self,
        library: Library,
        embedder: Callable[[], Embedder | None] = lambda: None,
        cache: EmbeddingCache | None = None,
        signature: Callable[[], object] = lambda: None,
        background: bool = True,
    ) -> None:
        self.library = library
        self.make_embedder = embedder
        self.embedder: Embedder | None = None
        self.embedder_tried = False
        self.cache = cache
        self.signature = signature
        self.background = background
        self.index: Index | None = None
        self.built_for: object = None
        self.lock = threading.Lock()

    @classmethod
    def site(cls) -> Search:
        cache_dir = Path(os.environ.get("AGENTIC_SEARCH_CACHE", Path.home() / ".cache" / "atle-search"))

        def embedder() -> Embedder | None:
            if os.environ.get("AGENTIC_SEARCH_EMBEDDER", "") != "fastembed":
                return None
            try:
                return FastEmbedder()
            except Exception:  # a missing package or model: search by keywords alone
                logger.exception("search: no embedding model, keywords only")
                return None

        def signature() -> object:
            from apps.blog.paths import POSTS_ROOT

            if not POSTS_ROOT.is_dir():
                return ()
            return tuple(
                sorted((p.name, p.stat().st_mtime_ns) for p in POSTS_ROOT.glob("*/*") if p.name in {"meta.yaml", "content.md"})
            )

        wanted = os.environ.get("AGENTIC_SEARCH_EMBEDDER", "") == "fastembed"
        cache = EmbeddingCache(cache_dir / "embeddings.sqlite3") if wanted else None
        return cls(Library.site(), embedder, cache, signature)

    @property
    def semantic(self) -> bool:
        """Whether the current index searches by meaning too (its embeddings are ready)."""
        return self.index is not None and self.index.vectors is not None

    def current(self) -> Index:
        with self.lock:
            now = self.signature()
            if self.index is None or now != self.built_for:
                self.index = Index(self.library.passages())
                self.built_for = now
                self.embed(self.index)
            return self.index

    def embed(self, index: Index) -> None:
        if not self.embedder_tried:
            self.embedder_tried = True
            self.embedder = self.make_embedder()
        if self.embedder is None or self.cache is None or not index.passages:
            return
        if self.background:
            threading.Thread(target=self.vectors_for, args=(index,), daemon=True, name="search-embed").start()
        else:
            self.vectors_for(index)

    def vectors_for(self, index: Index) -> None:
        import numpy as np

        embedder, cache = self.embedder, self.cache
        assert embedder is not None and cache is not None
        try:
            keys = [p.key for p in index.passages]
            known = cache.get(embedder.name, keys)
            missing = [p for p in index.passages if p.key not in known]
            for start in range(0, len(missing), 64):
                batch = missing[start : start + 64]
                vectors = embedder.documents([p.text for p in batch])
                made = {p.key: np.asarray(v, dtype=np.float32).tobytes() for p, v in zip(batch, vectors)}
                cache.put(embedder.name, made)
                known.update(made)
            matrix = np.stack([np.frombuffer(known[key], dtype=np.float32) for key in keys])
            matrix /= np.linalg.norm(matrix, axis=1, keepdims=True).clip(min=1e-12)
            index.vectors = matrix
            logger.info("search: %d passages embedded (%d new)", len(keys), len(missing))
        except Exception:
            logger.exception("search: embedding failed, keywords only")

    def find(self, query: str, limit: int = 20, per_document: int = 2) -> list[Hit]:
        """The passages that best answer the query, at most a couple from any one document, so one long page
        can't fill the list."""
        query = query.strip()
        if not query:
            return []
        index = self.current()
        rankings = [index.by_keywords(query, 100)]
        if index.vectors is not None and self.embedder is not None:
            rankings.append(index.by_meaning(self.embedder.query(query), 100))
        hits: list[Hit] = []
        shown: dict[str, int] = {}
        for row, score in index.fused(rankings, 400):
            passage = index.passages[row]
            href = passage.document.href
            if shown.get(href, 0) >= per_document:
                continue
            shown[href] = shown.get(href, 0) + 1
            hits.append(Hit(passage, self.excerpt(passage.text, Index.terms(query)), score))
            if len(hits) == limit:
                break
        return hits

    @staticmethod
    def excerpt(text: str, terms: list[str], words: int = 45) -> str:
        """About `words` words of the passage, around the first query word it contains, as HTML with the query's
        words marked."""
        tokens = text.split()
        stems = [term[:5] for term in terms if len(term) > 2]
        first = next((i for i, token in enumerate(tokens) if any(s in token.lower() for s in stems)), 0)
        start = max(0, min(first - words // 3, len(tokens) - words))
        shown = tokens[start : start + words]
        marked = []
        for token in shown:
            escaped = html.escape(token)
            marked.append(f"<mark>{escaped}</mark>" if any(s in token.lower() for s in stems) else escaped)
        return ("… " if start > 0 else "") + " ".join(marked) + (" …" if start + words < len(tokens) else "")
