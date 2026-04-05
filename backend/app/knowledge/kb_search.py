"""Strands tool: kb_search — Semantic search over the local Knowledge Base.

This tool allows the agent to query the local FAISS-based KB to enrich
interpretations with detailed astrological and tarot knowledge (SOP Step 4).

The index must be built beforehand using:
    python -m app.knowledge.indexer
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from typing import Any

import faiss
import numpy as np
from strands import tool

from app.knowledge.indexer import (
    FAISS_INDEX_FILE,
    METADATA_FILE,
    EMBEDDING_MODEL_NAME,
    EMBEDDING_DIM,
    ChunkMetadata,
    load_index,
    load_chunks,
)

logger = logging.getLogger(__name__)

# Lazy-loaded singletons
_index: faiss.IndexFlatIP | None = None
_metadata: list[ChunkMetadata] | None = None
_chunks: list[str] | None = None
_model: Any = None  # SentenceTransformer instance


def _get_model():
    """Lazy-load the sentence-transformers embedding model."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        logger.info("Loading embedding model: %s", EMBEDDING_MODEL_NAME)
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return _model


def _get_index_and_meta() -> tuple[faiss.IndexFlatIP, list[ChunkMetadata], list[str]]:
    """Lazy-load the FAISS index, metadata, and chunk texts."""
    global _index, _metadata, _chunks
    if _index is None or _metadata is None or _chunks is None:
        _index, _metadata = load_index()
        _chunks = load_chunks()
    return _index, _metadata, _chunks


def search(
    query: str,
    discipline: str | None = None,
    domain: str | None = None,
    language: str = "fr",
    top_k: int = 5,
    score_threshold: float = 0.6,
) -> list[dict[str, Any]]:
    """Perform semantic search on the KB.

    Args:
        query: Natural language query.
        discipline: Filter by discipline (astrology, tarot).
        domain: Filter by domain (love, career, health, spirituality, money, family, general).
        language: Filter by language (fr, en, es). Default: fr.
        top_k: Maximum number of results. Default: 5.
        score_threshold: Minimum relevance score (0-1). Default: 0.6.

    Returns:
        List of result dicts with keys: text, score, discipline, subdiscipline,
        domain, heading, source_file.
    """
    index, metadata, chunks = _get_index_and_meta()
    model = _get_model()

    # Embed the query
    query_vec = model.encode([query], normalize_embeddings=True)
    query_np = np.array(query_vec, dtype=np.float32)

    # Search more candidates to filter after
    search_k = min(top_k * 5, index.ntotal)
    scores, indices = index.search(query_np, search_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue
        if score < score_threshold:
            continue

        meta = metadata[idx]

        # Apply filters
        if discipline and meta.discipline.lower() != discipline.lower():
            continue
        if domain and domain.lower() != "general" and meta.domain.lower() != domain.lower():
            continue
        if language and meta.language.lower() != language.lower():
            continue

        results.append({
            "text": chunks[idx],
            "score": round(float(score), 4),
            "discipline": meta.discipline,
            "subdiscipline": meta.subdiscipline,
            "domain": meta.domain,
            "heading": meta.heading,
            "source_file": meta.source_file,
        })

        if len(results) >= top_k:
            break

    return results


@tool
def kb_search(
    query: str,
    discipline: str = "",
    domain: str = "",
    top_k: int = 5,
) -> str:
    """Recherche sémantique dans la base de connaissances AstroVoice.

    Cherche les fragments les plus pertinents dans le corpus d'astrologie
    et de tarot pour enrichir les interprétations. Utilise cette fonction
    dans l'étape 4 du SOP pour enrichir le contexte.

    Args:
        query: Requête en langage naturel (ex: "Soleil en Scorpion maison 8 amour").
        discipline: Filtre par discipline : "astrology" ou "tarot". Laisser vide pour tout.
        domain: Filtre par domaine : "love", "career", "health", "spirituality",
                "money", "family", "general". Laisser vide pour tout.
        top_k: Nombre maximum de résultats (défaut: 5).

    Returns:
        JSON avec les fragments pertinents trouvés dans la KB.
    """
    try:
        results = search(
            query=query,
            discipline=discipline if discipline else None,
            domain=domain if domain else None,
            language="fr",
            top_k=top_k,
            score_threshold=0.35,
        )

        if not results:
            return json.dumps({
                "status": "no_results",
                "message": "Aucun fragment pertinent trouvé dans la KB (score < 0.35).",
                "query": query,
                "filters": {"discipline": discipline, "domain": domain},
            }, ensure_ascii=False)

        return json.dumps({
            "status": "ok",
            "count": len(results),
            "query": query,
            "filters": {"discipline": discipline, "domain": domain},
            "fragments": results,
        }, ensure_ascii=False)

    except FileNotFoundError:
        return json.dumps({
            "status": "error",
            "message": "L'index KB n'est pas encore construit. Exécuter: python -m app.knowledge.indexer",
        }, ensure_ascii=False)
    except Exception as e:
        logger.exception("KB search error")
        return json.dumps({
            "status": "error",
            "message": f"Erreur lors de la recherche KB: {str(e)}",
        }, ensure_ascii=False)
