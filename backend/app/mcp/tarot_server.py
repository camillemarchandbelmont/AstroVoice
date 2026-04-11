"""MCP server exposing AstroVoice tarot and knowledge-base tools via FastMCP.

Tools exposed:
    - draw_cards: Tirage de tarot (CSPRNG)
    - kb_search: Recherche sémantique dans la base de connaissances

Usage:
    # stdio transport (default)
    python -m app.mcp.tarot_server

    # SSE transport
    python -m app.mcp.tarot_server --transport sse
"""

from __future__ import annotations

import sys

from fastmcp import FastMCP

mcp = FastMCP("AstroVoice - Tarot & Connaissances")


# ── Tarot Draw ───────────────────────────────────────────────────────────────


@mcp.tool()
def draw_cards(
    spread_type: str = "three_card",
    deck: str = "marseille",
    question: str = "",
) -> str:
    """Effectue un tirage de tarot avec des cartes choisies aléatoirement (CSPRNG).

    Tire les cartes du tarot selon le type de tirage demandé.
    Utilise un générateur aléatoire cryptographiquement sécurisé (secrets.SystemRandom).
    Chaque carte peut être droite ou renversée (50/50).

    Args:
        spread_type: Type de tirage — "single", "three_card", "celtic_cross",
                     "relationship", "career". Défaut: "three_card".
        deck: Tradition du deck — "marseille" ou "rider_waite". Défaut: "marseille".
        question: Question optionnelle du consultant pour contextualiser le tirage.

    Returns:
        JSON string contenant le tirage complet avec cartes, positions et interprétations.
    """
    from app.tools.voyance.tarot import draw_cards as _impl

    return _impl(spread_type=spread_type, deck=deck, question=question)


# ── Knowledge Base Search ────────────────────────────────────────────────────


@mcp.tool()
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
    from app.knowledge.kb_search import kb_search as _impl

    return _impl(query=query, discipline=discipline, domain=domain, top_k=top_k)


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    transport = "sse" if "--transport" in sys.argv and "sse" in sys.argv else "stdio"
    mcp.run(transport=transport)
