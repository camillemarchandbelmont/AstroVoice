"""Tests for the Knowledge Base — corpus, indexer, and kb_search tool.

Covers:
- Corpus structure and frontmatter
- Indexer: parsing, chunking, index building
- kb_search tool: search functionality, filtering, error handling
- SOP integration: kb_search in tools list and SOP Step 4
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
import yaml

from app.knowledge.indexer import (
    CORPUS_DIR,
    INDEX_DIR,
    FAISS_INDEX_FILE,
    METADATA_FILE,
    EMBEDDING_DIM,
    CHUNK_SIZE_CHARS,
    MIN_CHUNK_CHARS,
    ChunkMetadata,
    CorpusDocument,
    parse_md_file,
    chunk_document,
    load_corpus,
    load_index,
    load_chunks,
)
from app.knowledge.kb_search import kb_search, search


# ═══════════════════════════════════════════════════════════════
# Corpus structure tests
# ═══════════════════════════════════════════════════════════════

class TestCorpusStructure:
    """Tests for the corpus Markdown files."""

    def test_corpus_directory_exists(self):
        assert CORPUS_DIR.exists(), f"Corpus directory missing: {CORPUS_DIR}"

    def test_corpus_has_astrology_signs(self):
        signs_dir = CORPUS_DIR / "astrology" / "signs"
        assert signs_dir.exists()
        sign_files = list(signs_dir.glob("*.md"))
        assert len(sign_files) == 12, f"Expected 12 sign files, got {len(sign_files)}"

    def test_corpus_has_astrology_planets(self):
        planets_dir = CORPUS_DIR / "astrology" / "planets"
        assert planets_dir.exists()
        planet_files = list(planets_dir.glob("*.md"))
        assert len(planet_files) == 10, f"Expected 10 planet files, got {len(planet_files)}"

    def test_corpus_has_astrology_houses(self):
        houses_dir = CORPUS_DIR / "astrology" / "houses"
        assert houses_dir.exists()
        house_files = list(houses_dir.glob("*.md"))
        assert len(house_files) == 12, f"Expected 12 house files, got {len(house_files)}"

    def test_corpus_has_astrology_aspects(self):
        aspects_dir = CORPUS_DIR / "astrology" / "aspects"
        assert aspects_dir.exists()
        aspect_files = list(aspects_dir.glob("*.md"))
        assert len(aspect_files) == 5, f"Expected 5 aspect files, got {len(aspect_files)}"

    def test_corpus_has_tarot_major_arcana(self):
        arcana_dir = CORPUS_DIR / "tarot" / "major_arcana"
        assert arcana_dir.exists()
        arcana_files = list(arcana_dir.glob("*.md"))
        assert len(arcana_files) == 22, f"Expected 22 arcana files, got {len(arcana_files)}"

    def test_corpus_has_tarot_spreads(self):
        spreads_dir = CORPUS_DIR / "tarot" / "spreads"
        assert spreads_dir.exists()
        spread_files = list(spreads_dir.glob("*.md"))
        assert len(spread_files) == 5, f"Expected 5 spread files, got {len(spread_files)}"

    def test_corpus_has_tarot_guide(self):
        guide = CORPUS_DIR / "tarot" / "guide.md"
        assert guide.exists()

    def test_total_corpus_files(self):
        all_md = list(CORPUS_DIR.rglob("*.md"))
        assert len(all_md) == 67, f"Expected 67 corpus files, got {len(all_md)}"

    def test_all_files_have_frontmatter(self):
        """Every corpus MD file must have YAML frontmatter."""
        for md_file in CORPUS_DIR.rglob("*.md"):
            raw = md_file.read_text(encoding="utf-8")
            assert raw.startswith("---"), (
                f"{md_file.name} missing frontmatter (must start with ---)"
            )
            # Check it has closing ---
            second_dash = raw.index("---", 3)
            assert second_dash > 3, f"{md_file.name} has incomplete frontmatter"

    def test_frontmatter_has_required_fields(self):
        """Every frontmatter must have discipline, subdiscipline, language."""
        required = {"discipline", "subdiscipline", "language"}
        for md_file in CORPUS_DIR.rglob("*.md"):
            raw = md_file.read_text(encoding="utf-8")
            fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
            assert fm_match, f"{md_file.name} has no valid frontmatter"
            meta = yaml.safe_load(fm_match.group(1))
            assert isinstance(meta, dict), f"{md_file.name} frontmatter is not a dict"
            for field in required:
                assert field in meta, f"{md_file.name} missing frontmatter field: {field}"

    def test_astrology_files_have_astrology_discipline(self):
        for md_file in (CORPUS_DIR / "astrology").rglob("*.md"):
            raw = md_file.read_text(encoding="utf-8")
            fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
            meta = yaml.safe_load(fm_match.group(1))
            assert meta["discipline"] == "astrology", (
                f"{md_file.name} should have discipline=astrology"
            )

    def test_tarot_files_have_tarot_discipline(self):
        for md_file in (CORPUS_DIR / "tarot").rglob("*.md"):
            raw = md_file.read_text(encoding="utf-8")
            fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
            meta = yaml.safe_load(fm_match.group(1))
            assert meta["discipline"] == "tarot", (
                f"{md_file.name} should have discipline=tarot"
            )

    def test_all_files_have_french_language(self):
        for md_file in CORPUS_DIR.rglob("*.md"):
            raw = md_file.read_text(encoding="utf-8")
            fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
            meta = yaml.safe_load(fm_match.group(1))
            assert meta["language"] == "fr", (
                f"{md_file.name} should have language=fr"
            )

    def test_sign_files_have_expected_names(self):
        expected = {
            "aries", "taurus", "gemini", "cancer", "leo", "virgo",
            "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
        }
        signs_dir = CORPUS_DIR / "astrology" / "signs"
        actual = {f.stem for f in signs_dir.glob("*.md")}
        assert actual == expected, f"Missing or extra sign files: {expected ^ actual}"

    def test_planet_files_have_expected_names(self):
        expected = {
            "sun", "moon", "mercury", "venus", "mars",
            "jupiter", "saturn", "uranus", "neptune", "pluto",
        }
        planets_dir = CORPUS_DIR / "astrology" / "planets"
        actual = {f.stem for f in planets_dir.glob("*.md")}
        assert actual == expected, f"Missing or extra planet files: {expected ^ actual}"

    def test_aspect_files_have_expected_names(self):
        expected = {"conjunction", "opposition", "trine", "square", "sextile"}
        aspects_dir = CORPUS_DIR / "astrology" / "aspects"
        actual = {f.stem for f in aspects_dir.glob("*.md")}
        assert actual == expected

    def test_spread_files_have_expected_names(self):
        expected = {"single", "three_card", "celtic_cross", "relationship", "career"}
        spreads_dir = CORPUS_DIR / "tarot" / "spreads"
        actual = {f.stem for f in spreads_dir.glob("*.md")}
        assert actual == expected


# ═══════════════════════════════════════════════════════════════
# Indexer — parsing tests
# ═══════════════════════════════════════════════════════════════

class TestParsing:
    """Tests for MD file parsing."""

    def test_parse_sign_file(self):
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "aries.md")
        assert doc is not None
        assert doc.discipline == "astrology"
        assert doc.subdiscipline == "signs"
        assert doc.language == "fr"
        assert "Bélier" in doc.content

    def test_parse_tarot_file(self):
        doc = parse_md_file(CORPUS_DIR / "tarot" / "major_arcana" / "00_fool.md")
        assert doc is not None
        assert doc.discipline == "tarot"
        assert doc.subdiscipline == "major_arcana"
        assert "Mat" in doc.content

    def test_parse_nonexistent_file(self):
        doc = parse_md_file(Path("/nonexistent/file.md"))
        assert doc is None

    def test_parse_extracts_headings(self):
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "aries.md")
        assert doc is not None
        assert len(doc.headings) > 0

    def test_parse_extracts_source(self):
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "aries.md")
        assert doc is not None
        assert doc.source == "corpus_v1"


class TestChunking:
    """Tests for document chunking."""

    def test_chunk_produces_output(self):
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "aries.md")
        assert doc is not None
        chunks = chunk_document(doc)
        assert len(chunks) > 0

    def test_chunk_text_not_empty(self):
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "aries.md")
        chunks = chunk_document(doc)
        for text, heading in chunks:
            assert len(text.strip()) >= MIN_CHUNK_CHARS

    def test_chunk_has_heading(self):
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "aries.md")
        chunks = chunk_document(doc)
        for text, heading in chunks:
            assert heading, "Each chunk must have a heading"

    def test_chunk_size_reasonable(self):
        """No chunk should be absurdly large."""
        doc = parse_md_file(CORPUS_DIR / "astrology" / "signs" / "scorpio.md")
        chunks = chunk_document(doc)
        for text, heading in chunks:
            assert len(text) < CHUNK_SIZE_CHARS * 3, (
                f"Chunk too large: {len(text)} chars"
            )

    def test_empty_content_produces_no_chunks(self):
        doc = CorpusDocument(filepath=Path("test.md"), content="")
        chunks = chunk_document(doc)
        assert len(chunks) == 0

    def test_short_content_produces_one_chunk(self):
        doc = CorpusDocument(
            filepath=Path("test.md"),
            content="A" * 200,  # Above MIN_CHUNK_CHARS
            headings=["Test"],
        )
        chunks = chunk_document(doc)
        assert len(chunks) == 1


class TestLoadCorpus:
    """Tests for corpus loading."""

    def test_load_corpus_returns_docs(self):
        docs = load_corpus()
        assert len(docs) == 67, f"Expected 67 docs, got {len(docs)}"

    def test_all_docs_have_discipline(self):
        docs = load_corpus()
        for doc in docs:
            assert doc.discipline in ("astrology", "tarot"), (
                f"{doc.filepath.name}: unexpected discipline '{doc.discipline}'"
            )

    def test_docs_have_content(self):
        docs = load_corpus()
        for doc in docs:
            assert len(doc.content.strip()) > 50, (
                f"{doc.filepath.name}: content too short"
            )


# ═══════════════════════════════════════════════════════════════
# Index tests
# ═══════════════════════════════════════════════════════════════

class TestIndex:
    """Tests for the FAISS index."""

    def test_index_files_exist(self):
        assert FAISS_INDEX_FILE.exists(), "FAISS index file missing"
        assert METADATA_FILE.exists(), "Metadata file missing"
        chunks_file = INDEX_DIR / "kb_chunks.json"
        assert chunks_file.exists(), "Chunks file missing"

    def test_load_index_succeeds(self):
        index, metadata = load_index()
        assert index.ntotal > 0
        assert len(metadata) > 0
        assert index.ntotal == len(metadata)

    def test_index_dimension(self):
        index, _ = load_index()
        assert index.d == EMBEDDING_DIM, (
            f"Expected {EMBEDDING_DIM} dims, got {index.d}"
        )

    def test_metadata_has_required_fields(self):
        _, metadata = load_index()
        for meta in metadata:
            assert isinstance(meta, ChunkMetadata)
            assert meta.discipline in ("astrology", "tarot")
            assert meta.language == "fr"
            assert meta.source_file

    def test_chunks_match_metadata_count(self):
        _, metadata = load_index()
        chunks = load_chunks()
        assert len(chunks) == len(metadata), (
            f"Chunks ({len(chunks)}) != metadata ({len(metadata)})"
        )

    def test_chunk_texts_not_empty(self):
        chunks = load_chunks()
        for i, chunk in enumerate(chunks):
            assert len(chunk.strip()) > 0, f"Chunk {i} is empty"

    def test_index_has_astrology_chunks(self):
        _, metadata = load_index()
        astro_count = sum(1 for m in metadata if m.discipline == "astrology")
        assert astro_count > 0, "No astrology chunks in index"

    def test_index_has_tarot_chunks(self):
        _, metadata = load_index()
        tarot_count = sum(1 for m in metadata if m.discipline == "tarot")
        assert tarot_count > 0, "No tarot chunks in index"


# ═══════════════════════════════════════════════════════════════
# kb_search function tests
# ═══════════════════════════════════════════════════════════════

class TestKbSearchFunction:
    """Tests for the search() function (not the @tool)."""

    def test_search_returns_results(self):
        results = search("Bélier signe de feu", score_threshold=0.2)
        assert len(results) > 0

    def test_search_results_have_required_keys(self):
        results = search("Soleil en astrologie")
        for r in results:
            assert "text" in r
            assert "score" in r
            assert "discipline" in r
            assert "heading" in r
            assert "source_file" in r

    def test_search_scores_are_valid(self):
        results = search("Le Mat tarot")
        for r in results:
            assert 0 <= r["score"] <= 1.0, f"Invalid score: {r['score']}"

    def test_search_discipline_filter_astrology(self):
        results = search("amour relation", discipline="astrology")
        for r in results:
            assert r["discipline"] == "astrology"

    def test_search_discipline_filter_tarot(self):
        results = search("tirage carte", discipline="tarot")
        for r in results:
            assert r["discipline"] == "tarot"

    def test_search_top_k_limit(self):
        results = search("planète", top_k=3)
        assert len(results) <= 3

    def test_search_threshold_filters(self):
        """With a very high threshold, few or no results should appear."""
        results = search("xyz random gibberish", score_threshold=0.95)
        assert len(results) == 0

    def test_search_aries_finds_aries(self):
        """Searching for Bélier should find the Aries document."""
        results = search("Bélier signe feu Mars courage", score_threshold=0.2)
        assert len(results) > 0
        # At least one result should mention Bélier or aries
        texts_combined = " ".join(r["text"] for r in results)
        assert "Bélier" in texts_combined or "aries" in texts_combined.lower()

    def test_search_fool_card_finds_tarot(self):
        """Searching for Le Mat should find tarot content."""
        results = search("Le Mat arcane majeur voyage liberté", discipline="tarot", score_threshold=0.2)
        assert len(results) > 0

    def test_search_scorpio_love(self):
        """Searching for Scorpion amour should find relevant content."""
        results = search("Scorpion amour passion intensité", discipline="astrology")
        assert len(results) > 0


# ═══════════════════════════════════════════════════════════════
# kb_search tool tests
# ═══════════════════════════════════════════════════════════════

class TestKbSearchTool:
    """Tests for the @tool kb_search."""

    def test_tool_returns_json_string(self):
        result = kb_search(query="astrologie Bélier")
        assert isinstance(result, str)
        data = json.loads(result)
        assert isinstance(data, dict)

    def test_tool_ok_status(self):
        result = json.loads(kb_search(query="Soleil planète identité"))
        assert result["status"] == "ok"
        assert result["count"] > 0
        assert "fragments" in result

    def test_tool_fragments_structure(self):
        result = json.loads(kb_search(query="Lune émotions"))
        if result["status"] == "ok":
            for frag in result["fragments"]:
                assert "text" in frag
                assert "score" in frag
                assert "discipline" in frag

    def test_tool_discipline_filter(self):
        result = json.loads(kb_search(query="tirage carte", discipline="tarot"))
        if result["status"] == "ok":
            for frag in result["fragments"]:
                assert frag["discipline"] == "tarot"

    def test_tool_no_results_status(self):
        """Searching for nonsense should return no_results."""
        result = json.loads(kb_search(query="xyzzy foobar baz qux"))
        assert result["status"] == "no_results"

    def test_tool_preserves_query(self):
        query = "Mars énergie action courage"
        result = json.loads(kb_search(query=query))
        assert result.get("query") == query

    def test_tool_preserves_filters(self):
        result = json.loads(kb_search(
            query="trigone aspect harmonique",
            discipline="astrology",
            domain="love",
        ))
        assert result["filters"]["discipline"] == "astrology"
        assert result["filters"]["domain"] == "love"

    def test_tool_top_k_parameter(self):
        result = json.loads(kb_search(query="maison astrologie", top_k=2))
        if result["status"] == "ok":
            assert result["count"] <= 2

    def test_tool_handles_index_not_found(self):
        """If index files are missing, tool should return error gracefully."""
        with patch("app.knowledge.kb_search.load_index", side_effect=FileNotFoundError("no index")):
            with patch("app.knowledge.kb_search._index", None):
                with patch("app.knowledge.kb_search._metadata", None):
                    with patch("app.knowledge.kb_search._chunks", None):
                        result = json.loads(kb_search(query="test"))
                        assert result["status"] == "error"


# ═══════════════════════════════════════════════════════════════
# SOP integration tests
# ═══════════════════════════════════════════════════════════════

class TestSopKbIntegration:
    """Tests for KB integration in the SOP and agent."""

    def test_sop_mentions_kb_search(self):
        from app.agent.sop import SOP_DEFAULT
        assert "kb_search" in SOP_DEFAULT

    def test_sop_step4_is_kb(self):
        from app.agent.sop import SOP_DEFAULT
        assert "Knowledge Base" in SOP_DEFAULT
        assert "Phase future" not in SOP_DEFAULT

    def test_sop_step4_has_must_keywords(self):
        from app.agent.sop import SOP_DEFAULT
        # Step 4 should have MUST directives for KB usage
        step4_match = re.search(
            r"Step 4.*?Step 5", SOP_DEFAULT, re.DOTALL
        )
        assert step4_match, "Step 4 not found in SOP"
        step4 = step4_match.group()
        assert "MUST" in step4
        assert "kb_search" in step4

    def test_sop_tools_table_includes_kb_search(self):
        from app.agent.sop import SOP_DEFAULT
        assert "kb_search" in SOP_DEFAULT
        # Should be in the tools table (FR or EN)
        assert any(kw in SOP_DEFAULT for kw in [
            "Recherche sémantique", "base de connaissances",
            "knowledge base", "Semantic search", "knowledge_base",
        ])

    def test_agent_has_kb_search_tool(self):
        from app.agent.astrovoice_agent import ALL_TOOLS, KB_TOOLS
        tool_names = [t.__name__ for t in ALL_TOOLS]
        assert "kb_search" in tool_names
        assert len(KB_TOOLS) == 1

    def test_agent_has_9_tools_total(self):
        from app.agent.astrovoice_agent import ALL_TOOLS
        assert len(ALL_TOOLS) == 13, (
            f"Expected 13 tools (5 astro + 5 voyance + 1 kb + 2 memory), got {len(ALL_TOOLS)}"
        )
