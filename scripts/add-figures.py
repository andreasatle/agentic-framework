"""Put the images AgentSwarm drew for a finished document on its page, in one step, from the folder of its
illustrated copy (`agentswarm illustrate` writes it: page.html, document.md and the .svg files): the page with
its images, the same images in the Markdown download, and the PDF printed again, committed together. The text
must be the published one, word for word, so the entry in tutorials.json stays as it is.

    uv run python scripts/add-figures.py ~/agentswarm-runs/<run>/figures/trial-<n> <page>

<page> is the page's name on the site: lora-qlora for static/agentswarm/lora-qlora.html. The Markdown links to the
images by their full address, so that they show in a downloaded file too. Adding a document again with
add-tutorial.py puts back the page without images.
"""

import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "src/web/static/agentswarm"
sys.path.insert(0, str(ROOT / "src"))
from web.seo import SITE  # noqa: E402


def portable(text: str) -> str:
    """The Markdown for download, as scripts/tutorial-markdown.py makes it (its name can't be imported)."""
    spec = importlib.util.spec_from_file_location("tutorial_markdown", ROOT / "scripts/tutorial-markdown.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.portable(text)


class IllustratedPage:
    """One page of the site, and the illustrated copy of its document."""

    # an image and its caption, as AgentSwarm writes them: a paragraph of two lines. In a page's Markdown that has
    # images already, their files have the full address
    FIGURE = re.compile(r"!\[[^\]\n]*\]\((?:https://[^)\s]*/)?([\w-]+\.svg)\)\n\*Figure \d+\. [^\n]*\*\n?")

    def __init__(self, copy: Path, name: str) -> None:
        self.copy = copy.expanduser().resolve()
        self.name = name
        self.html, self.md, self.pdf = (STATIC / f"{name}.{kind}" for kind in ("html", "md", "pdf"))
        self.images = STATIC / name  # the folder of the page's images
        self.document = (self.copy / "document.md").read_text()
        self.files = self.FIGURE.findall(self.document)

    @classmethod
    def words(cls, markdown: str) -> list[str]:
        """The text without its images, as words: blank lines don't count."""
        return cls.FIGURE.sub("", markdown).split()

    def check(self) -> None:
        if not self.html.is_file() or not self.md.is_file():
            sys.exit(f"no page called {self.name} on the site")
        if not self.files:
            sys.exit(f"{self.copy} has no images")
        if self.words(portable(self.document)) != self.words(self.md.read_text()):
            sys.exit(f"{self.name}: the text of {self.copy} is not the published one")

    def add(self) -> None:
        self.check()
        shutil.rmtree(self.images, ignore_errors=True)  # an earlier set of images
        self.images.mkdir()
        for file in self.files:
            shutil.copyfile(self.copy / file, self.images / file)
        shutil.copyfile(self.copy / "page.html", self.html)
        address = f"{SITE}/static/agentswarm/{self.name}"
        self.md.write_text(
            self.FIGURE.sub(
                lambda m: m[0].replace(f"]({m[1]})", f"]({address}/{m[1]})"), portable(self.document)
            )
        )
        self.pdf.unlink(missing_ok=True)  # printed again from the new page
        subprocess.run(["scripts/tutorial-pdfs.sh"], cwd=ROOT, check=True)
        paths = [str(p.relative_to(ROOT)) for p in (self.html, self.md, self.pdf, self.images)]
        subprocess.run(["git", "add", "--all", *paths], cwd=ROOT, check=True)
        message = f"Writing page: {len(self.files)} images in {self.name}, drawn by AgentSwarm"
        subprocess.run(["git", "commit", "-q", "-m", message, "--", *paths], cwd=ROOT, check=True)
        print(f"{self.name}: {len(self.files)} images added; deploy to put them online")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    IllustratedPage(Path(sys.argv[1]), sys.argv[2]).add()
