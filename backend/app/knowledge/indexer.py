"""Indexer — Reads corpus MD files, chunks them, embeds and stores in FAISS.

This module builds the local vector index from the Markdown corpus.
Each MD file has a YAML frontmatter with metadata (discipline, subdiscipline,
domain, language, tone, source). The content is split into chunks of
300-500 tokens with overlap, embedded with sentence-transformers, and stored
in a FAISS index alongside metadata.

Usage:
    python -m app.knowledge.indexer          # Build/rebuild index
    python -m app.knowledge.indexer --force   # Force rebuild even if index exists
"""

from __future__ import annotations

import json
import logging
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path

import faiss
import numpy as np
import yaml

logger = logging.getLogger(__name__)

# Paths
CORPUS_DIR = Path(__file__).parent / "corpus"
INDEX_DIR = Path(__file__).parent / "index"
FAISS_INDEX_FILE = INDEX_DIR / "kb.faiss"
METADATA_FILE = INDEX_DIR / "kb_metadata.json"

# Chunking settings
CHUNK_SIZE_CHARS = 1200      # ~300-400 tokens
CHUNK_OVERLAP_CHARS = 200    # ~50 tokens overlap
MIN_CHUNK_CHARS = 100        # Minimum chunk size to index

# Embedding model
EMBEDDING_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
EMBEDDING_DIM = 384  # Output dimension of the model


@dataclass(frozen=True)
class ChunkMetadata:
    """Metadata for a single indexed chunk."""
    chunk_id: int
    source_file: str
    discipline: str
    subdiscipline: str
    domain: str
    language: str
    tone: str
    source: str
    heading: str
    text_preview: str  # First 100 chars for debugging


@dataclass
class CorpusDocument:
    """A parsed corpus document (MD file + frontmatter)."""
    filepath: Path
    discipline: str = ""
    subdiscipline: str = ""
    domain: str = "general"
    language: str = "fr"
    tone: str = "interpretive"
    source: str = "corpus_v1"
    content: str = ""
    headings: list[str] = field(default_factory=list)


def parse_md_file(filepath: Path) -> CorpusDocument | None:
    """Parse a Markdown file with optional YAML frontmatter.

    Args:
        filepath: Path to the .md file.

    Returns:
        CorpusDocument or None if parsing fails.
    """
    try:
        raw = filepath.read_text(encoding="utf-8")
    except Exception as e:
        logger.warning("Cannot read %s: %s", filepath, e)
        return None

    doc = CorpusDocument(filepath=filepath)

    # Extract YAML frontmatter (between --- delimiters)
    fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.DOTALL)
    if fm_match:
        try:
            meta = yaml.safe_load(fm_match.group(1))
            if isinstance(meta, dict):
                doc.discipline = meta.get("discipline", "")
                doc.subdiscipline = meta.get("subdiscipline", "")
                doc.domain = meta.get("domain", "general")
                doc.language = meta.get("language", "fr")
                doc.tone = meta.get("tone", "interpretive")
                doc.source = meta.get("source", "corpus_v1")
        except yaml.YAMLError as e:
            logger.warning("Bad frontmatter in %s: %s", filepath, e)
        doc.content = raw[fm_match.end():]
    else:
        doc.content = raw

    # Extract headings
    doc.headings = re.findall(r"^#+\s+(.+)$", doc.content, re.MULTILINE)

    return doc


def chunk_document(doc: CorpusDocument) -> list[tuple[str, str]]:
    """Split a document into overlapping chunks.

    Splits on paragraph boundaries (double newline), then groups paragraphs
    into chunks of ~CHUNK_SIZE_CHARS with CHUNK_OVERLAP_CHARS overlap.

    Args:
        doc: Parsed corpus document.

    Returns:
        List of (chunk_text, heading) tuples.
    """
    # Split into paragraphs
    paragraphs = re.split(r"\n\n+", doc.content.strip())
    paragraphs = [p.strip() for p in paragraphs if p.strip()]

    if not paragraphs:
        return []

    chunks: list[tuple[str, str]] = []
    current_chunk = ""
    current_heading = doc.headings[0] if doc.headings else doc.filepath.stem

    for para in paragraphs:
        # Track headings
        heading_match = re.match(r"^#+\s+(.+)$", para)
        if heading_match:
            current_heading = heading_match.group(1)

        # If adding this paragraph exceeds the limit, save current and start new
        if current_chunk and len(current_chunk) + len(para) + 2 > CHUNK_SIZE_CHARS:
            if len(current_chunk) >= MIN_CHUNK_CHARS:
                chunks.append((current_chunk, current_heading))
            # Overlap: keep the last portion
            overlap_start = max(0, len(current_chunk) - CHUNK_OVERLAP_CHARS)
            current_chunk = current_chunk[overlap_start:] + "\n\n" + para
        else:
            current_chunk = current_chunk + "\n\n" + para if current_chunk else para

    # Last chunk
    if current_chunk and len(current_chunk) >= MIN_CHUNK_CHARS:
        chunks.append((current_chunk, current_heading))

    return chunks


def load_corpus() -> list[CorpusDocument]:
    """Load all Markdown files from the corpus directory.

    Returns:
        List of parsed CorpusDocument objects.
    """
    docs = []
    if not CORPUS_DIR.exists():
        logger.warning("Corpus directory does not exist: %s", CORPUS_DIR)
        return docs

    for md_file in sorted(CORPUS_DIR.rglob("*.md")):
        doc = parse_md_file(md_file)
        if doc and doc.content.strip():
            docs.append(doc)

    logger.info("Loaded %d corpus documents from %s", len(docs), CORPUS_DIR)
    return docs


def build_index(force: bool = False) -> tuple[faiss.IndexFlatIP, list[ChunkMetadata]]:
    """Build the FAISS index from the corpus.

    Args:
        force: If True, rebuild even if index already exists.

    Returns:
        Tuple of (FAISS index, list of chunk metadata).
    """
    # Check if index already exists
    if not force and FAISS_INDEX_FILE.exists() and METADATA_FILE.exists():
        logger.info("Index already exists. Use --force to rebuild.")
        return load_index()

    # Load corpus
    docs = load_corpus()
    if not docs:
        logger.error("No corpus documents found in %s", CORPUS_DIR)
        raise RuntimeError(f"No corpus documents found in {CORPUS_DIR}")

    # Chunk all documents
    all_chunks: list[tuple[str, str, CorpusDocument]] = []
    for doc in docs:
        for chunk_text, heading in chunk_document(doc):
            all_chunks.append((chunk_text, heading, doc))

    logger.info("Created %d chunks from %d documents", len(all_chunks), len(docs))

    if not all_chunks:
        raise RuntimeError("No chunks generated from corpus")

    # Load embedding model
    from sentence_transformers import SentenceTransformer

    logger.info("Loading embedding model: %s", EMBEDDING_MODEL_NAME)
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    # Embed all chunks
    texts = [chunk_text for chunk_text, _, _ in all_chunks]
    logger.info("Embedding %d chunks...", len(texts))
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
    embeddings_np = np.array(embeddings, dtype=np.float32)

    # Build FAISS index (Inner Product = cosine similarity with normalized vectors)
    index = faiss.IndexFlatIP(EMBEDDING_DIM)
    index.add(embeddings_np)

    # Build metadata
    metadata = []
    for i, (chunk_text, heading, doc) in enumerate(all_chunks):
        relative_path = str(doc.filepath.relative_to(CORPUS_DIR))
        meta = ChunkMetadata(
            chunk_id=i,
            source_file=relative_path,
            discipline=doc.discipline,
            subdiscipline=doc.subdiscipline,
            domain=doc.domain,
            language=doc.language,
            tone=doc.tone,
            source=doc.source,
            heading=heading,
            text_preview=chunk_text[:100].replace("\n", " "),
        )
        metadata.append(meta)

    # Save index and metadata
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(FAISS_INDEX_FILE))

    meta_dicts = [asdict(m) for m in metadata]
    METADATA_FILE.write_text(json.dumps(meta_dicts, ensure_ascii=False, indent=2), encoding="utf-8")

    # Also save the raw chunk texts for retrieval
    chunks_file = INDEX_DIR / "kb_chunks.json"
    chunks_file.write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")

    logger.info(
        "Index built: %d vectors (%d dim) saved to %s",
        index.ntotal, EMBEDDING_DIM, FAISS_INDEX_FILE,
    )
    return index, metadata


def load_index() -> tuple[faiss.IndexFlatIP, list[ChunkMetadata]]:
    """Load a previously built FAISS index and metadata.

    Returns:
        Tuple of (FAISS index, list of chunk metadata).

    Raises:
        FileNotFoundError: If index files don't exist.
    """
    if not FAISS_INDEX_FILE.exists():
        raise FileNotFoundError(f"FAISS index not found: {FAISS_INDEX_FILE}")
    if not METADATA_FILE.exists():
        raise FileNotFoundError(f"Metadata not found: {METADATA_FILE}")

    index = faiss.read_index(str(FAISS_INDEX_FILE))

    raw_meta = json.loads(METADATA_FILE.read_text(encoding="utf-8"))
    metadata = [ChunkMetadata(**m) for m in raw_meta]

    logger.info("Loaded index: %d vectors, %d metadata entries", index.ntotal, len(metadata))
    return index, metadata


def load_chunks() -> list[str]:
    """Load the raw chunk texts from the index directory.

    Returns:
        List of chunk text strings.
    """
    chunks_file = INDEX_DIR / "kb_chunks.json"
    if not chunks_file.exists():
        raise FileNotFoundError(f"Chunks file not found: {chunks_file}")

    return json.loads(chunks_file.read_text(encoding="utf-8"))


# CLI entry point
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    force = "--force" in sys.argv
    index, metadata = build_index(force=force)
    print(f"\n✅ Index built: {index.ntotal} chunks indexed.")
