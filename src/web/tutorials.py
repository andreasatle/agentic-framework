"""Tutorials and guides written by AgentSwarm, and essays written for the project, listed on the Writing page
(/blog).

They are static pages under static/agentswarm/ (the blog renders posts without math, and these are full of
it), listed newest first in tutorials.json beside this file; essays (written by Claude for the project, not by the
swarm) are listed the same way in essays.json. They are added by hand: AgentSwarm never
writes to this repository.
"""

import json
from dataclasses import dataclass
from pathlib import Path


STATIC = Path(__file__).with_name("static")


@dataclass(frozen=True)
class Tutorial:
    href: str
    title: str
    date: str  # YYYY-MM-DD
    summary: str
    # its place in the AI engineering series, a sort key with gaps so a new chapter fits between two (10, 20, ...);
    # None for a tutorial outside the series. The Writing page numbers the chapters 1, 2, 3 in this order.
    chapter: int | None = None
    # its shelf on the Writing page, one of TOPICS, for a tutorial outside the series; none puts it under the last
    topic: str | None = None

    def beside(self, suffix: str) -> str | None:
        """The page's download in another format (its PDF, its Markdown), when the file is beside the page.
        PDFs are printed by scripts/tutorial-pdfs.sh; the Markdown is the swarm's document, copied as it is."""
        href = self.href.removesuffix(".html") + suffix
        return href if (STATIC / href.removeprefix("/static/")).is_file() else None

    @property
    def pdf(self) -> str | None:
        return self.beside(".pdf")

    @property
    def markdown(self) -> str | None:
        return self.beside(".md")


LISTING = Path(__file__).with_name("tutorials.json")
TUTORIALS: tuple[Tutorial, ...] = tuple(Tutorial(**entry) for entry in json.loads(LISTING.read_text()))
# the AI engineering series, chapter by chapter, from how a model works inside to running AI in production
SERIES: tuple[Tutorial, ...] = tuple(
    sorted((t for t in TUTORIALS if t.chapter is not None), key=lambda t: t.chapter or 0)
)
# the shelves of the tutorials outside the series, in the order the Writing page shows them (2026-12-18: one list
# of 33, with the series' chapters listed twice, had grown too long to find anything in)
TOPICS: tuple[tuple[str, str, str], ...] = (
    ("research", "AI research and ideas", "Scaling, reasoning, interpretability, world models and agent safety."),
    ("mathematics", "Mathematics, proof and Lean", "Machine-checked proof, its history, and what it means for AI."),
    ("practice", "AI in practice", "What AI has delivered in business, with documented cases, data governance and SEO."),
    ("beyond", "Beyond AI", "Guides on other subjects, written the same way."),
)


@dataclass(frozen=True)
class Shelf:
    key: str
    title: str
    about: str
    tutorials: tuple[Tutorial, ...]


SHELVES: tuple[Shelf, ...] = tuple(
    shelf
    for shelf in (
        Shelf(
            key,
            title,
            about,
            tuple(
                t
                for t in TUTORIALS
                if t.chapter is None
                and (t.topic == key or (key == TOPICS[-1][0] and t.topic not in {k for k, _, _ in TOPICS}))
            ),
        )
        for key, title, about in TOPICS
    )
    if shelf.tutorials
)
ESSAYS: tuple[Tutorial, ...] = tuple(
    Tutorial(**entry) for entry in json.loads(LISTING.with_name("essays.json").read_text())
)
