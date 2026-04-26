"""Tool result capture for forwarding visual data to the voice WebSocket client.

When tools like draw_cards execute during a voice session, we need their full JSON
results to render visual components (tarot cards, natal charts, etc.) in the browser.

We monkeypatch the internal _tool_func on each DecoratedFunctionTool so the original
tool object (with all Strands metadata) stays intact, but we intercept the return value.

Uses a thread-safe queue since Strands may execute tools in worker threads.
"""

import copy
import json
import logging
import queue
from typing import Any

logger = logging.getLogger(__name__)

# Tools whose results should be forwarded to the browser for visual rendering
VISUAL_TOOLS = {
    "draw_cards", "get_natal_chart", "get_transits", "get_weekly_transits",
    "get_horoscope", "get_compatibility",
    "calculate_numerology", "draw_runes", "draw_oracle", "channel_intuitive",
}


def patch_tools_for_voice(tools: list, result_queue: queue.Queue) -> list:
    """Deep-copy visual tools and patch their _tool_func to capture results.

    Returns a new list where visual tools are patched copies (originals untouched).
    Non-visual tools are shared as-is.
    """
    patched = []
    for tool in tools:
        name = getattr(tool, "tool_name", "")
        if name in VISUAL_TOOLS and hasattr(tool, "_tool_func"):
            patched_tool = copy.copy(tool)
            original_func = patched_tool._tool_func

            def make_interceptor(orig, tool_name):
                def interceptor(*args, **kwargs):
                    result = orig(*args, **kwargs)
                    _capture_result(tool_name, result, result_queue)
                    return result
                return interceptor

            patched_tool._tool_func = make_interceptor(original_func, name)
            patched.append(patched_tool)
            logger.info("Patched tool %s for voice result capture", name)
        else:
            patched.append(tool)
    return patched


def _capture_result(tool_name: str, result: Any, result_queue: queue.Queue) -> None:
    """Parse tool result and push to thread-safe queue for WebSocket forwarding."""
    try:
        if isinstance(result, str):
            data = json.loads(result)
        elif isinstance(result, dict):
            data = result
        else:
            data = None

        if data is not None:
            result_queue.put_nowait({
                "tool_name": tool_name,
                "data": data,
            })
            logger.info("Captured visual tool result: %s (queue size: %d)",
                         tool_name, result_queue.qsize())
    except (json.JSONDecodeError, TypeError) as e:
        logger.warning("Could not parse tool result for %s: %s", tool_name, e)
