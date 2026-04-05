"""AstroVoice Backend - Main entry point.

Creates a FastAPI application using ag-ui-strands that exposes the Strands Agent
via the AG-UI protocol. The frontend connects to this server via SSE to communicate
with the agent.

Endpoints:
    POST /       - AG-UI agent endpoint (SSE streaming) with guardrails
    GET  /ping   - Health check
"""

import json
import logging
import os
import sys
from contextlib import asynccontextmanager

# Force UTF-8 mode on Windows to avoid charmap codec errors with emojis/unicode
os.environ["PYTHONUTF8"] = "1"
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import uvicorn
from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from ag_ui.core import RunAgentInput
from ag_ui.encoder import EventEncoder
from ag_ui_strands import StrandsAgent

from app.agent.astrovoice_agent import create_agent
from app.config import settings
from app.guardrails import check_input, filter_output
from app.voice.ws_handler import voice_ws_handler

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Lazily initialized agent
_agui_agent: StrandsAgent | None = None


def _get_agent() -> StrandsAgent:
    """Lazy-initialize the Strands Agent on first request."""
    global _agui_agent
    if _agui_agent is None:
        strands_agent = create_agent()
        _agui_agent = StrandsAgent(
            agent=strands_agent,
            name="ASTRA",
            description="Agent de consultation multidisciplinaire - astrologie, tarot, voyance",
        )
        logger.info("ASTRA agent initialized")
    return _agui_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — agent is initialized lazily on first request."""
    logger.info("AstroVoice AG-UI server starting on port %s", settings.BACKEND_PORT)
    yield
    logger.info("AstroVoice AG-UI server shutting down")


app = FastAPI(title="AstroVoice - ASTRA", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/ping")
async def ping():
    """Health check — does not require agent initialization."""
    return {"status": "healthy"}


@app.post("/")
async def agent_endpoint(input_data: RunAgentInput, request: Request):
    """AG-UI agent endpoint with guardrails.

    1. Check user input for safety concerns (distress, medical)
    2. Forward to Strands Agent if safe
    3. Filter agent output (PII masking)
    """
    # Extract the last user message for guardrail check
    last_user_msg = ""
    if input_data.messages:
        for msg in reversed(input_data.messages):
            if msg.role == "user":
                last_user_msg = msg.content if isinstance(msg.content, str) else str(msg.content)
                break

    # Input guardrails
    if last_user_msg:
        input_check = check_input(last_user_msg)
        if not input_check.is_safe:
            logger.info("Guardrail triggered: %s", input_check.flags)
            # Return a redirect message as an SSE stream (AG-UI compatible)
            from ag_ui.core import (
                EventType,
                RunStartedEvent,
                TextMessageStartEvent,
                TextMessageContentEvent,
                TextMessageEndEvent,
                RunFinishedEvent,
            )
            import uuid

            msg_id = str(uuid.uuid4())
            run_id = input_data.run_id or str(uuid.uuid4())
            thread_id = input_data.thread_id or str(uuid.uuid4())

            accept_header = request.headers.get("accept")
            encoder = EventEncoder(accept=accept_header)

            async def guardrail_stream():
                yield encoder.encode(RunStartedEvent(
                    type=EventType.RUN_STARTED,
                    thread_id=thread_id,
                    run_id=run_id,
                ))
                yield encoder.encode(TextMessageStartEvent(
                    type=EventType.TEXT_MESSAGE_START,
                    message_id=msg_id,
                    role="assistant",
                ))
                yield encoder.encode(TextMessageContentEvent(
                    type=EventType.TEXT_MESSAGE_CONTENT,
                    message_id=msg_id,
                    delta=input_check.redirect_message,
                ))
                yield encoder.encode(TextMessageEndEvent(
                    type=EventType.TEXT_MESSAGE_END,
                    message_id=msg_id,
                ))
                yield encoder.encode(RunFinishedEvent(
                    type=EventType.RUN_FINISHED,
                    thread_id=thread_id,
                    run_id=run_id,
                ))

            return StreamingResponse(
                guardrail_stream(),
                media_type=encoder.get_content_type(),
            )

    # Forward to agent
    agent = _get_agent()
    accept_header = request.headers.get("accept")
    encoder = EventEncoder(accept=accept_header)

    async def filtered_event_generator():
        async for event in agent.run(input_data):
            # Apply output filter on text content events
            if hasattr(event, "delta") and isinstance(event.delta, str):
                event.delta = filter_output(event.delta)
            try:
                yield encoder.encode(event)
            except Exception as e:
                from ag_ui.core import RunErrorEvent, EventType
                error_event = RunErrorEvent(
                    type=EventType.RUN_ERROR,
                    message=f"Encoding error: {str(e)}",
                    code="ENCODING_ERROR",
                )
                yield encoder.encode(error_event)
                break

    return StreamingResponse(
        filtered_event_generator(),
        media_type=encoder.get_content_type(),
    )


@app.websocket("/ws")
async def voice_endpoint(ws: WebSocket):
    """WebSocket endpoint for real-time voice conversations with Nova Sonic."""
    await voice_ws_handler(ws)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower(),
    )
