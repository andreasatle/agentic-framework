import os

from fastapi.testclient import TestClient

from web.search import Document, EmbeddingCache, Index, Library, Passage, PassageReader, Search
from web.tutorials import Tutorial

PAGE = """<html><head><title>x</title><style>p{}</style></head><body><nav><p>Work Writing Play About and more nav words here</p></nav>
<h1>Retrieval</h1><h2>Why keywords still matter</h2>
<p>Exact terms such as error codes and function names are found by BM25 where embeddings blur them together.</p>
<p>Short.</p>
<h2>Fusing rankings</h2>
<ul><li>Reciprocal rank fusion adds one over sixty plus the rank from <em>every</em> list a passage appears in.</li></ul>
<p>A claim with a citation<sup id="fnref:1"><a class="footnote-ref" href="#fn:1">1</a></sup> stays a passage without the footnote's number.</p>
<h2>References</h2>
<ul><li>Robertson, S. and Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond.</li></ul>
<div class="footnote"><ol><li id="fn:1"><p>Cormack, G. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods.&#160;<a class="footnote-backref" href="#fnref:1">&#8617;</a><a class="footnote-backref" href="#fnref2:1">&#8617;</a></p></li></ol></div>
<h2>Closing</h2>
<p>Math is skipped: <math><mi>x</mi></math> and the sentence around it still counts as a passage of text.</p>
</body></html>"""


class FakeEmbedder:
    """Two dimensions: how much a text is about cats, and about everything else."""

    name = "fake"

    def __init__(self) -> None:
        self.embedded = 0

    def vector(self, text: str) -> list[float]:
        return [1.0 if "feline" in text or "cat" in text else 0.0, 0.1]

    def documents(self, texts: list[str]) -> list[list[float]]:
        self.embedded += len(texts)
        return [self.vector(t) for t in texts]

    def query(self, text: str) -> list[float]:
        return self.vector(text)


def library(tmp_path, posts=()) -> Library:
    (tmp_path / "agentswarm").mkdir()
    (tmp_path / "agentswarm" / "retrieval.html").write_text(PAGE)
    entry = Tutorial(href="/static/agentswarm/retrieval.html", title="Retrieval done well", date="2026-12-01", summary="")
    return Library([(entry, "AgentSwarm")], lambda: list(posts), static=tmp_path)


class TestPassageReader:
    def test_paragraphs_and_list_items_with_their_section(self) -> None:
        passages = PassageReader.read(PAGE)
        assert passages[0] == (
            "Why keywords still matter",
            "Exact terms such as error codes and function names are found by BM25 where embeddings blur them together.",
        )
        assert passages[1][0] == "Fusing rankings"
        assert "from every list" in passages[1][1]

    def test_navigation_math_and_short_blocks_are_left_out(self) -> None:
        texts = [text for _, text in PassageReader.read(PAGE)]
        assert not any("nav words" in t for t in texts)
        assert "Short." not in texts
        assert any(t.startswith("Math is skipped: and the sentence") for t in texts)

    def test_tex_is_left_out(self) -> None:
        page = r"<p>The energy $$E(z) = \lVert P(z) - g \rVert$$ is small when the prediction $\hat z$ is near the goal \(g\) state.</p>"
        assert PassageReader.read(page) == [("", "The energy is small when the prediction is near the goal state.")]

    def test_reference_lists_and_footnote_marks_are_left_out(self) -> None:
        texts = [text for _, text in PassageReader.read(PAGE)]
        assert "A claim with a citation stays a passage without the footnote's number." in texts
        assert not any("Robertson" in t or "Cormack" in t or "↩" in t for t in texts)


class TestPassage:
    def test_the_link_scrolls_to_the_passage_by_its_first_words(self) -> None:
        document = Document(href="/blog/abc", title="t", kind="Blog", date="2026-01-01")
        passage = Passage(document, "", "Self-supervised learning, in short: a model predicts the hidden part")
        assert passage.link == "/blog/abc#:~:text=Self%2Dsupervised%20learning%2C%20in%20short%3A%20a%20model%20predicts%20the"


class TestSearch:
    def test_keywords_find_the_passage_and_mark_the_words(self, tmp_path) -> None:
        hits = Search(library(tmp_path)).find("reciprocal rank fusion")
        assert hits[0].passage.section == "Fusing rankings"
        assert "<mark>Reciprocal</mark>" in hits[0].excerpt
        assert hits[0].passage.document.title == "Retrieval done well"

    def test_blog_posts_are_searched_too(self, tmp_path) -> None:
        post = Document(href="/blog/p1", title="On cats", kind="Blog", date="2025-05-05")
        hits = Search(library(tmp_path, [(post, "<p>A post about felines, written long ago for the blog by its author.</p>")])).find("felines")
        assert [h.passage.document.href for h in hits] == ["/blog/p1"]

    def test_meaning_finds_what_the_words_miss(self, tmp_path) -> None:
        post = Document(href="/blog/p1", title="Pets", kind="Blog", date="2025-05-05")
        lib = library(tmp_path, [(post, "<p>The feline slept on the warm windowsill all afternoon long, as usual.</p>")])
        embedder = FakeEmbedder()
        search = Search(lib, lambda: embedder, EmbeddingCache(tmp_path / "cache.sqlite3"), background=False)
        hits = search.find("cat")
        assert search.semantic
        assert hits[0].passage.document.href == "/blog/p1"

    def test_embeddings_are_cached_across_restarts(self, tmp_path) -> None:
        lib = library(tmp_path)
        cache = tmp_path / "cache.sqlite3"
        first, second = FakeEmbedder(), FakeEmbedder()
        Search(lib, lambda: first, EmbeddingCache(cache), background=False).find("rank")
        Search(lib, lambda: second, EmbeddingCache(cache), background=False).find("rank")
        assert first.embedded == 4 and second.embedded == 0

    def test_the_index_is_rebuilt_when_the_blog_changes(self, tmp_path) -> None:
        posts: list = []
        version = [0]
        search = Search(library(tmp_path, posts), signature=lambda: version[0])
        assert search.find("zebras") == []
        posts.append((Document("/blog/z", "Zebras", "Blog", "2026-01-01"), "<p>Zebras are striped and live on the plains of Africa in herds.</p>"))
        version[0] += 1
        assert search.find("zebras")[0].passage.document.href == "/blog/z"

    def test_one_document_fills_at_most_two_places(self, tmp_path) -> None:
        hits = Search(library(tmp_path)).find("passage rank terms math")
        assert len(hits) == 2

    def test_an_empty_or_symbol_query_finds_nothing(self, tmp_path) -> None:
        search = Search(library(tmp_path))
        assert search.find("  ") == []
        search.find('"*) OR')  # FTS syntax in the query must not raise


class TestIndex:
    def test_the_whole_phrase_comes_first_then_words_close_together(self) -> None:
        document = Document("/d", "D", "Essay", "2026-01-01")
        index = Index([
            Passage(document, "", "fusion of rank lists, which is called reciprocal by some, is at length here"),
            Passage(document, "", "reciprocal rank fusion merges"),
            Passage(document, "", "fusion " * 20 + "rank reciprocal"),
        ])
        assert index.by_keywords("reciprocal rank fusion", 10) == [1, 2, 0]

    def test_a_quoted_phrase_must_appear_as_written(self) -> None:
        document = Document("/d", "D", "Essay", "2026-01-01")
        index = Index([Passage(document, "", "rank fusion"), Passage(document, "", "fusion rank")])
        assert index.by_keywords('"fusion rank"', 10) == [1]

    def test_question_words_are_not_searched_for(self) -> None:
        assert Index.terms("What is Lean good for?") == ["lean"]
        assert Index.terms("what is it") == ["what", "is", "it"]  # nothing left: search them after all

    def test_passages_with_every_word_come_first(self) -> None:
        document = Document("/d", "D", "Essay", "2026-01-01")
        index = Index([Passage(document, "", "fusion fusion fusion fusion"), Passage(document, "", "rank fusion, at length here")])
        assert index.by_keywords("rank fusion", 10) == [1, 0]

    def test_fusion_rewards_agreement(self) -> None:
        index = Index([])
        fused = index.fused([[1, 2, 3], [3, 2, 9]], 10)
        assert fused[0][0] in (2, 3) and {row for row, _ in fused} == {1, 2, 3, 9}


class TestSearchPage:
    def test_the_page_answers_and_links_to_the_passage(self) -> None:
        os.environ.setdefault("ADMIN_PASSWORD", "test-password")
        os.environ.setdefault("ADMIN_USERNAME", "admin")
        from web.api import app

        client = TestClient(app)
        page = client.get("/search", params={"q": "sparse autoencoders"})
        assert page.status_code == 200
        assert "#:~:text=" in page.text
        found = client.get("/search", params={"q": "sparse autoencoders", "format": "json"}).json()
        assert found and all(hit["link"].startswith("/") for hit in found)
        assert 'href="/blog"' in page.text
        emptied = client.get("/search", params={"q": " "}, follow_redirects=False)
        assert emptied.status_code == 303 and emptied.headers["location"] == "/blog"
