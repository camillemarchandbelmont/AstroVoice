"""WebSocket handler bridging browser audio to BidiAgent.

Protocol (JSON messages over WebSocket):

Browser → Backend:
  {"type": "start"}                           — Start voice session
  {"type": "audio", "data": "<base64 pcm>"}  — Audio chunk from mic
  {"type": "text", "text": "..."}             — Text input (fallback)
  {"type": "stop"}                            — End voice session

Backend → Browser:
  {"type": "audio", "data": "<base64 pcm>", "sample_rate": 24000}  — Audio from Nova
  {"type": "transcript", "role": "user"|"assistant", "text": "...", "is_final": bool}
  {"type": "tool_call", "name": "...", "args": "..."}
  {"type": "tool_result", "name": "...", "data": {...}}
  {"type": "error", "message": "..."}
  {"type": "started"}                         — Session ready
  {"type": "stopped"}                         — Session ended
"""

import asyncio
import json
import logging
import queue

from fastapi import WebSocket, WebSocketDisconnect
from strands.experimental.bidi.types.events import BidiAudioInputEvent

from app.agent.astrovoice_agent import ALL_TOOLS
from app.voice.bidi_agent import create_bidi_agent
from app.voice.tool_result_hook import patch_tools_for_voice

logger = logging.getLogger(__name__)


async def voice_ws_handler(ws: WebSocket) -> None:
    """Handle a single voice WebSocket session."""
    await ws.accept()
    agent = None
    receive_task = None
    tool_result_task = None

    try:
        # Wait for "start" message
        raw = await ws.receive_text()
        msg = json.loads(raw)
        if msg.get("type") != "start":
            await ws.send_json({"type": "error", "message": "Expected start message"})
            await ws.close()
            return

        # Create BidiAgent with patched tools to capture visual results
        # Use thread-safe queue since tools execute in worker threads
        tool_result_queue: queue.Queue = queue.Queue()
        patched_tools = patch_tools_for_voice(ALL_TOOLS, tool_result_queue)
        agent = create_bidi_agent(tools=patched_tools)
        await agent.start()
        await ws.send_json({"type": "started"})
        logger.info("Voice session started")

        # Background task: poll thread-safe queue and forward tool results → WebSocket
        async def forward_tool_results():
            try:
                while True:
                    try:
                        result = tool_result_queue.get_nowait()
                        logger.info("Forwarding tool result to browser: %s", result["tool_name"])
                        await ws.send_json({
                            "type": "tool_result",
                            "name": result["tool_name"],
                            "data": result["data"],
                        })
                    except queue.Empty:
                        await asyncio.sleep(0.1)
            except asyncio.CancelledError:
                # Drain remaining items before exit
                while not tool_result_queue.empty():
                    try:
                        result = tool_result_queue.get_nowait()
                        await ws.send_json({
                            "type": "tool_result",
                            "name": result["tool_name"],
                            "data": result["data"],
                        })
                    except (queue.Empty, Exception):
                        break
            except Exception as e:
                logger.error("Tool result forwarding error: %s", e)

        tool_result_task = asyncio.create_task(forward_tool_results())

        # Background task: forward BidiAgent output events → WebSocket
        async def forward_output():
            try:
                async for event in agent.receive():
                    event_type = event.get("type", "")

                    if event_type == "bidi_audio_stream":
                        await ws.send_json({
                            "type": "audio",
                            "data": event["audio"],
                            "sample_rate": event.get("sample_rate", 24000),
                        })

                    elif event_type == "bidi_transcript_stream":
                        await ws.send_json({
                            "type": "transcript",
                            "role": event["role"],
                            "text": event.get("current_transcript") or event["text"],
                            "is_final": event.get("is_final", False),
                        })

                    elif event_type == "tool_use_stream":
                        tool_use = event.get("current_tool_use", {})
                        await ws.send_json({
                            "type": "tool_call",
                            "name": tool_use.get("name", ""),
                            "args": str(tool_use.get("input", "")),
                        })

                    elif event_type == "bidi_interruption":
                        await ws.send_json({"type": "interrupted"})

                    elif event_type == "bidi_error":
                        await ws.send_json({
                            "type": "error",
                            "message": event.get("message", "Unknown error"),
                        })

            except WebSocketDisconnect:
                pass
            except Exception as e:
                logger.error("Output forwarding error: %s", e)
                try:
                    await ws.send_json({"type": "error", "message": str(e)})
                except Exception:
                    pass

        receive_task = asyncio.create_task(forward_output())

        # Main loop: forward WebSocket input → BidiAgent
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            msg_type = msg.get("type", "")

            if msg_type == "audio":
                await agent.send(BidiAudioInputEvent(
                    audio=msg["data"],
                    format="pcm",
                    sample_rate=16000,
                    channels=1,
                ))

            elif msg_type == "text":
                await agent.send(msg.get("text", ""))

            elif msg_type == "stop":
                break

    except WebSocketDisconnect:
        logger.info("Voice WebSocket disconnected")
    except Exception as e:
        logger.error("Voice session error: %s", e)
        try:
            await ws.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        for task in [receive_task, tool_result_task]:
            if task and not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        if agent:
            try:
                await agent.stop()
            except Exception:
                pass
        try:
            await ws.send_json({"type": "stopped"})
        except Exception:
            pass
        logger.info("Voice session ended")
