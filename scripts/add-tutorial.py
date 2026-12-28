"""Add a swarm document to the writing page in one step, from its AgentSwarm run folder: the page, its Markdown
and PDF beside it, and its entry in tutorials.json (newest first), committed together. The summary is made from
what the page says about itself (its reader, its sections, its sources and its audit); edit the entry by hand if
you want a better one. Adding a run again replaces its files and entry. The site search picks the document up
at the next deploy, whose restart rebuilds the index.

    uv run python scripts/add-tutorial.py ~/agentswarm-runs/<name> [chapter | topic]

A chapter places it in the AI engineering series (a sort key with gaps: 10, 20, ...; see tutorials.py); adding a
run again keeps the chapter it had. A topic (research, mathematics, practice, beyond; see TOPICS in tutorials.py)
puts a tutorial outside the series on that shelf of the Writing page; adding it again keeps its topic.
"""

import datetime
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "src/web/static/agentswarm"
LISTING = ROOT / "src/web/tutorials.json"
sys.path.insert(0, str(ROOT / "src"))
from web.tutorials import TOPICS  # noqa: E402


class RunPage:
    """The facts a run's page.html states: its title, reader, sections, sources and audit."""

    NOTE = re.compile(
        r'<p class="note">Written by AgentSwarm on [^<]*? for (.*?), from sources', re.S
    )
    AUDIT = re.compile(r"found (\d+)% of cited statements fully supported")
    SECTION = re.compile(r"<h2[^>]*>(.*?)</h2>", re.S)
    TITLE = re.compile(r"<h1[^>]*>(.*?)</h1>|<title>(.*?)</title>", re.S)
    REFERENCE = re.compile(r"^\[\^\d+\]:", re.M)
    LEFT_OUT = ("references", "summary")
    NUMBER = re.compile(r"^\d+\.\s+")

    def __init__(self, run: Path) -> None:
        self.run = run
        self.page = (run / "page.html").read_text()
        self.document = (run / "board/document.md").read_text()

    @staticmethod
    def text(fragment: str) -> str:
        return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())

    def title(self) -> str:
        found = self.TITLE.search(self.page)
        if not found:
            sys.exit(f"{self.run}/page.html has no title")
        return self.text(found.group(1) or found.group(2)).removesuffix(" · AgentSwarm")

    def summary(self) -> str:
        reader = self.NOTE.search(self.page)
        audit = self.AUDIT.search(self.page)
        headings = [
            self.NUMBER.sub("", self.text(s)) for s in self.SECTION.findall(self.page)
        ]  # "1. What"
        sections = [s for s in headings if not s.lower().startswith(self.LEFT_OUT)]
        topics = "; ".join(s[0].lower() + s[1:] for s in sections)
        sources = len(self.REFERENCE.findall(self.document))
        checked = (
            f" ({audit.group(1)}% of a sampled audit fully supported)" if audit else ""
        )
        # a reader described in whole sentences: the first, going on from "For" ("Someone in applied ...")
        first = re.split(r"\.(?:\s|$)", self.text(reader.group(1)))[0] if reader else ""
        first = re.sub(r"^(Someone|An?)\b", lambda m: m.group(1).lower(), first)
        who = f"For {first}: " if first else ""
        return f"{who}{topics}; from {sources} sources, every cited statement checked{checked}."


class WritingPage:
    """The writing page's listing and files for one run, written and committed together."""

    def __init__(self, run: Path, chapter: int | None = None, topic: str | None = None) -> None:
        self.run = run.expanduser().resolve()
        self.chapter = chapter
        self.topic = topic
        self.name = self.run.name
        self.page = RunPage(self.run)

    def add(self) -> None:
        html_file, md, pdf = (
            STATIC / f"{self.name}.{kind}" for kind in ("html", "md", "pdf")
        )
        html_file.write_text(self.page.page)
        subprocess.run(
            [
                "uv",
                "run",
                "python",
                "scripts/tutorial-markdown.py",
                str(self.run / "board/document.md"),
                str(md),
            ],
            cwd=ROOT,
            check=True,
        )
        pdf.unlink(missing_ok=True)  # printed again from the new page
        subprocess.run(["scripts/tutorial-pdfs.sh"], cwd=ROOT, check=True)
        title = self.list()
        files = [str(p.relative_to(ROOT)) for p in (html_file, md, pdf, LISTING)]
        subprocess.run(["git", "add", *files], cwd=ROOT, check=True)
        subprocess.run(
            [
                "git",
                "commit",
                "-q",
                "-m",
                f"Writing page: {title}, written by AgentSwarm; with its PDF and Markdown",
            ],
            cwd=ROOT,
            check=True,
        )
        print(
            f"added {self.name}: {title}\ndeploy to put it online and in the site search"
        )

    def list(self) -> str:
        """Its entry first in tutorials.json, replacing an earlier one (keeping its chapter); the file keeps its
        layout."""
        href = f"/static/agentswarm/{self.name}.html"
        listed = json.loads(LISTING.read_text())
        earlier = next((e for e in listed if e["href"] == href), {})
        entries = [e for e in listed if e["href"] != href]
        chapter = self.chapter if self.chapter is not None else earlier.get("chapter")
        topic = self.topic if self.topic is not None else earlier.get("topic")
        title = self.page.title()
        entry = {
            "href": href,
            "title": title,
            "date": datetime.date.today().isoformat(),
            "summary": self.page.summary(),
        }
        if chapter is not None:
            entry["chapter"] = chapter
        elif topic is not None:
            entry["topic"] = topic
        LISTING.write_text(
            json.dumps([entry, *entries], indent=1, ensure_ascii=False) + "\n"
        )
        return title


if __name__ == "__main__":
    topics = {key for key, _, _ in TOPICS}
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and not (sys.argv[2].isdigit() or sys.argv[2] in topics)):
        sys.exit(__doc__)
    place = sys.argv[2] if len(sys.argv) == 3 else None
    WritingPage(
        Path(sys.argv[1]),
        int(place) if place is not None and place.isdigit() else None,
        place if place is not None and not place.isdigit() else None,
    ).add()
