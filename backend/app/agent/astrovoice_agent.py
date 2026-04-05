"""AstroVoice Agent - Strands Agent with Claude on Bedrock.

This module creates the core Strands Agent that will be wrapped by ag-ui-strands
for AG-UI protocol compatibility. The agent uses Claude Opus via Amazon Bedrock.

Phase 0.7: SOP + KB + Memory 3 niveaux (SQLite).
"""

import logging

from strands import Agent
from strands.models.bedrock import BedrockModel

from app.config import settings
from app.tools.astro import get_natal_chart, get_transits, get_weekly_transits, get_horoscope, get_compatibility
from app.tools.voyance import draw_cards
from app.knowledge import kb_search
from app.memory import memory_read, memory_write
from app.agent.sop import build_system_prompt, SOP_DEFAULT
from app.agent.personas import ALL_PERSONAS, DEFAULT_PERSONA, Persona

logger = logging.getLogger(__name__)

# Liste des outils Strands à fournir à l'agent
ASTRO_TOOLS = [get_natal_chart, get_transits, get_weekly_transits, get_horoscope, get_compatibility]
TAROT_TOOLS = [draw_cards]
KB_TOOLS = [kb_search]
MEMORY_TOOLS = [memory_read, memory_write]
ALL_TOOLS = ASTRO_TOOLS + TAROT_TOOLS + KB_TOOLS + MEMORY_TOOLS


def create_agent(persona_id: str | None = None) -> Agent:
    """Create and configure the Strands Agent with Claude on Bedrock.

    Args:
        persona_id: Optional persona identifier. One of
                    "MENTOR_SPIRITUEL", "COACH_PSY_ASTRO", "CLASSIQUE".
                    Defaults to COACH_PSY_ASTRO.

    Returns:
        A configured Strands Agent instance ready to be wrapped by ag-ui-strands.
    """
    # Resolve persona
    persona: Persona = DEFAULT_PERSONA
    if persona_id and persona_id in ALL_PERSONAS:
        persona = ALL_PERSONAS[persona_id]
        logger.info("Using persona: %s", persona.name_fr)

    # Build SOP system prompt with persona
    system_prompt = build_system_prompt(persona)

    logger.info(
        "Creating Strands Agent with model=%s in region=%s (persona=%s)",
        settings.BEDROCK_MODEL_ID,
        settings.AWS_REGION,
        persona.persona_id,
    )

    model = BedrockModel(
        model_id=settings.BEDROCK_MODEL_ID,
        region_name=settings.AWS_REGION,
    )

    agent = Agent(
        model=model,
        system_prompt=system_prompt,
        tools=ALL_TOOLS,
        callback_handler=None,  # Disable PrintingCallbackHandler (breaks on Windows charmap)
    )

    logger.info(
        "Strands Agent created successfully with %d tools: %s",
        len(ALL_TOOLS),
        [t.__name__ for t in ALL_TOOLS],
    )
    return agent
