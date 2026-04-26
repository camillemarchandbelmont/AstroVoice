"""BidiAgent factory — Creates a Strands BidiAgent with Nova Sonic.

Reuses the same tools, SOP, and personas as the text agent.
"""

import logging

from strands.experimental.bidi import BidiAgent
from strands.experimental.bidi.models.nova_sonic import BidiNovaSonicModel

from app.agent.astrovoice_agent import ALL_TOOLS
from app.agent.sop import build_system_prompt
from app.agent.personas import DEFAULT_PERSONA
from app.config import settings

logger = logging.getLogger(__name__)


def create_bidi_agent(
    persona_id: str | None = None,
    tools: list | None = None,
    user_language: str = "fr",
) -> BidiAgent:
    """Create a BidiAgent with Nova Sonic for voice conversations.

    Args:
        persona_id: Optional persona identifier.
        tools: Optional tool list override (e.g., wrapped tools for result capture).
        user_language: Language code — "fr", "en", or "es". Defaults to "fr".
    """
    from app.agent.personas import ALL_PERSONAS

    persona = ALL_PERSONAS.get(persona_id, DEFAULT_PERSONA) if persona_id else DEFAULT_PERSONA
    system_prompt = build_system_prompt(persona, user_language=user_language)

    model = BidiNovaSonicModel(
        model_id=settings.NOVA_SONIC_MODEL_ID,
        provider_config={
            "audio": {
                "voice": settings.NOVA_SONIC_VOICE,
            },
        },
        client_config={
            "region": settings.NOVA_SONIC_REGION,
        },
    )

    agent = BidiAgent(
        model=model,
        system_prompt=system_prompt,
        tools=tools or ALL_TOOLS,
    )

    logger.info(
        "BidiAgent created with model=%s, voice=%s, %d tools",
        settings.NOVA_SONIC_MODEL_ID,
        settings.NOVA_SONIC_VOICE,
        len(ALL_TOOLS),
    )
    return agent
