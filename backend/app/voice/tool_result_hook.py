"""Hook that captures tool results for forwarding to the voice WebSocket client.

When tools like draw_cards execute during a voice session, we need their full JSON
results to render visual components (tarot cards, natal charts, etc.) in the browser.
"""

import asyncio
import json
import logging
from typing import Any

from strands.hooks.registry import HookProvider, HookRegistry
from strands.hooks.events import AfterToolCallEvent

logger = logging.getLogger(__name__)

# Tools whose results should be forwarded to the browser for visual rendering
VISUAL_TOOLS = {"draw_cards", "get_natal_chart", "get_transits", "get_weekly_transits",
                "get_horoscope", "get_compatibility"}


class ToolResultForwarder(HookProvider):
    """Captures tool results and pushes them to an asyncio queue."""

    def __init__(self, queue: asyncio.Queue):
        self._queue = queue

    def register_hooks(self, registry: HookRegistry, **kwargs: Any) -> None:
        registry.add_callback(AfterToolCallEvent, self._on_tool_result)

    def _on_tool_result(self, event: AfterToolCallEvent, **kwargs: Any) -> None:
        tool_name = event.tool_use.get("name", "")
        if tool_name not in VISUAL_TOOLS:
            return

        # Extract the result content
        try:
            result_content = event.result.get("content", [])
            # Strands tool results are a list of content blocks
            # Typically [{"text": "...json..."}] for our tools
            result_data = None
            for block in result_content:
                if isinstance(block, dict) and "text" in block:
                    try:
                        result_data = json.loads(block["text"])
                    except (json.JSONDecodeError, TypeError):
                        result_data = block["text"]
                    break

            if result_data is not None:
                self._queue.put_nowait({
                    "tool_name": tool_name,
                    "data": result_data,
                })
                logger.info("Captured visual tool result: %s", tool_name)
        except Exception as e:
            logger.error("Failed to capture tool result for %s: %s", tool_name, e)
