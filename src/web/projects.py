"""Project registry for the public site.

One entry per project page under /work/<slug>. The template for each page is
templates/work/<slug>.html; the fields here feed the cards on / and /work.
Order here is display order.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Project:
    slug: str
    title: str
    summary: str
    period: str
    status: str  # "active" | "complete" | "paused" | "archived"
    tags: tuple[str, ...] = field(default_factory=tuple)
    stat: str = ""
    stat_label: str = ""
    media: str = ""  # "video:<path>", "img:<path>", "canvas:<viz>", or ""
    poster: str = ""
    featured: bool = True


PROJECTS: tuple[Project, ...] = (
    Project(
        slug="agentswarm",
        title="AgentSwarm: teams of small agents, gated by a calibrated judge",
        summary=(
            "Independent teams of agents (executor, tester, red team, planner) move "
            "work up maturity levels on git branches, through gates. Teams never call "
            "each other, so nothing can deadlock. Language models produce, a calibrated "
            "judge decides, plain code controls."
        ),
        period="Oct 2026 – now",
        status="active",
        tags=("agents", "blackboard", "calibration", "LangChain", "LangGraph", "Pydantic"),
        stat="5",
        stat_label="parsers and interpreters built from empty stubs, each passing its official test suite",
        media="html:swarm",
    ),
    Project(
        slug="i-jepa-pathology",
        title="LeJEPA on histology: ImageNet-level features without a single label",
        summary=(
            "A ViT pretrained without labels on 90,000 PathMNIST tissue images with LeJEPA: "
            "views of the same image must agree, and the embeddings must look like an "
            "isotropic Gaussian. No teacher network, no tricks against collapse. Then a "
            "linear classifier on the frozen features, trained on 1% of the labels and "
            "tested on images from another clinic."
        ),
        period="Sep – Nov 2026",
        status="active",
        tags=("LeJEPA", "SIGReg", "ViT", "self-supervised", "medical imaging"),
        stat="89.0%",
        stat_label="with 1% of the labels, on another clinic's images (from scratch: 81.6%; ImageNet, fine-tuned: 89.6%)",
        media="img:/static/img/work/lejepa-views.jpg",
    ),
    Project(
        slug="video-jepa",
        title="Learning motion from video alone: V-JEPA and LeVJEPA on Push-T",
        summary=(
            "Two video encoders trained from scratch on Push-T clips, with no labels and no "
            "actions: V-JEPA predicts the hidden parts of a clip, LeVJEPA makes crops agree "
            "under SIGReg. Both learn motion; planning with them frozen shows what they don't "
            "keep."
        ),
        period="Nov 2026",
        status="complete",
        tags=("V-JEPA", "LeJEPA", "SIGReg", "video", "world models", "CEM"),
        stat="0.22 → 0.5",
        stat_label="velocity R², learned from video alone (an image world model trained with actions: 0.75)",
        media="img:/static/img/work/video-jepa-pusht.svg",
    ),
    Project(
        slug="jepa-ball-in-cup",
        title="Planning through a learned world model",
        summary=(
            "A JEPA world model trained from pixels on dm_control's ball-in-cup, "
            "driven by a CEM/MPC planner. Built from scratch to learn the whole "
            "loop: self-supervised pretraining, probing what the latent actually "
            "knows, and planning through it."
        ),
        period="Aug – Sep 2026",
        status="complete",
        tags=("JEPA", "world models", "CEM / MPC", "PyTorch"),
        stat="60% → 97%",
        stat_label="task success, random starts (n=30)",
        media="video:/static/img/work/ball-in-cup-solve.mp4",
        poster="/static/img/work/ball-in-cup-poster.jpg",
    ),
    Project(
        slug="hyperbolic-jepa",
        title="Hyperbolic latents for branching futures",
        summary=(
            "Does hyperbolic geometry help a predictor represent futures that fork? "
            "Tested on a grid maze against an identical Euclidean baseline. "
            "Answer so far: yes at low latent dimension, and it reverses at high dimension."
        ),
        period="Sep 2026 – now",
        status="active",
        tags=("JEPA", "hyperbolic geometry", "Poincaré ball", "research"),
        stat="41–55 / 70",
        stat_label="maze junctions favour hyperbolic at dim 8",
        media="canvas:maze",
    ),
    Project(
        slug="title-ocr",
        title="Multi-engine OCR for title documents",
        summary=(
            "Verbatim text from scanned deeds, mortgages and plats. LLM vision for "
            "prose and layout, pixel OCR for numbers, and a reconcile step checked "
            "by domain verifiers."
        ),
        period="Sep 2026 – now",
        status="active",
        tags=("OCR", "Claude / GPT vision", "Tesseract", "Textract"),
        stat="4 engines",
        stat_label="reconciled per page",
        media="html:ocr",
    ),
    Project(
        slug="arrowart",
        title="ArrowArt: pictures turned into arrow puzzles",
        summary=(
            "A picture becomes a board of one-coloured arrows. Tap an arrow and it slides out "
            "head first, if its path is clear. Boards are built backwards, by peeling, so "
            "every one is solvable and a player can never get stuck."
        ),
        period="Dec 2026",
        status="active",
        tags=("puzzles", "graph theory", "k-means", "JavaScript"),
        stat="126",
        stat_label="playable boards from emoji, every one solvable by construction",
        media="img:/static/img/work/arrowart-boards.png",
    ),
    Project(
        slug="governed-agents",
        title="Governed agent systems",
        summary=(
            "Years of building LLM agents that can be audited: typed state, "
            "planner–worker–critic loops, adversarial review. What worked, what "
            "didn't, and what carried over."
        ),
        period="2021 – 2026",
        status="archived",
        tags=("agents", "state machines", "Pydantic", "Rust"),
        stat="",
        stat_label="",
        media="html:fsm",
        featured=False,
    ),
)


def get_project(slug: str) -> Project | None:
    return next((p for p in PROJECTS if p.slug == slug), None)


@dataclass(frozen=True)
class Toy:
    """Something to play with, listed under /play: a game or an explorer that runs in the browser."""

    title: str
    summary: str
    href: str  # where it runs
    image: str
    tags: tuple[str, ...] = field(default_factory=tuple)
    more: str = ""  # a page on how it was made, if there is one
    made: str = ""
    references: tuple[tuple[str, str], ...] = ()  # (text, url): the methods it is built on


TOYS: tuple[Toy, ...] = (
    Toy(
        title="ArrowArt",
        summary=(
            "Pictures turned into arrow puzzles. Tap an arrow and it slides out head first, if its way is "
            "clear; clear the board and the picture is gone. 126 boards, every one solvable."
        ),
        href="/static/arrowart/index.html",
        image="/static/img/work/arrowart-boards.png",
        tags=("puzzle", "touch", "JavaScript"),
        more="/work/arrowart",
        made="Vibe-coded with Claude in less than an hour.",
    ),
    Toy(
        title="Mandelbrot explorer",
        summary=(
            "The Mandelbrot set and its Julia sets, drawn on the GPU as you drag and pinch. It zooms to about "
            "10^13: each pixel follows its small difference from one orbit computed in full precision."
        ),
        href="/static/mandelbrot/index.html",
        image="/static/img/work/mandelbrot-julia.jpg",
        tags=("fractals", "WebGL", "perturbation"),
        more="/play/mandelbrot",
        made=(
            "Started in Rust and WebAssembly in 2022, then Swift and Metal in 2024. This version was "
            "vibe-coded together with Claude in less than an hour."
        ),
    ),
    Toy(
        title="Ink in water",
        summary=(
            "Stir coloured ink with your fingers. The incompressible Navier–Stokes equations, solved on the GPU "
            "every frame: a pressure solve keeps the water from compressing, and small swirls are kept alive."
        ),
        href="/static/fluid/index.html",
        image="/static/img/work/fluid-ink.jpg",
        tags=("fluids", "WebGL", "Navier–Stokes"),
        made="Written by Claude at my request, in one conversation. The method is from the papers below.",
        references=(
            ("Jos Stam, Stable Fluids, SIGGRAPH 1999", "https://doi.org/10.1145/311535.311548"),
            (
                "Fedkiw, Stam and Jensen, Visual Simulation of Smoke, SIGGRAPH 2001",
                "https://doi.org/10.1145/383259.383260",
            ),
        ),
    ),
    Toy(
        title="Wave tank",
        summary=(
            "Waves on the GPU, with two numerical schemes side by side: tap for a ripple, paint slow glass or "
            "walls. The left half uses second-order finite differences and smears every pulse into a trail "
            "of ripples; the right half uses eighth order and keeps it clean."
        ),
        href="/static/wave/index.html",
        image="/static/img/work/wave-lens.jpg",
        tags=("waves", "WebGL", "finite differences"),
        made="Written by Claude at my request, in one conversation. The methods are from the papers below.",
        references=(
            (
                "Bengt Fornberg, Generation of Finite Difference Formulas on Arbitrarily Spaced Grids, "
                "Mathematics of Computation 1988",
                "https://doi.org/10.1090/S0025-5718-1988-0935077-0",
            ),
            (
                "Cerjan, Kosloff, Kosloff and Reshef, A nonreflecting boundary condition for discrete "
                "acoustic and elastic wave equations, Geophysics 1985",
                "https://doi.org/10.1190/1.1441945",
            ),
        ),
    ),
)
