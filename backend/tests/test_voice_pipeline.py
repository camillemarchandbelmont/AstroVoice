"""Integration tests for the voice pipeline.

Tests the tool_result_hook, ws_handler protocol, and _safe_send helper
WITHOUT requiring a real BidiAgent / Nova Sonic connection.
"""

import asyncio
import copy
import json
import queue
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from starlette.websockets import WebSocketState


# ═══════════════════════════════════════════════════════════════════════════════
# tool_result_hook — patch_tools_for_voice
# ═══════════════════════════════════════════════════════════════════════════════

class TestPatchToolsForVoice:
    """Verify tool patching intercepts results without breaking originals."""

    def _make_fake_tool(self, name: str, return_value: str = '{"ok": true}'):
        """Create a minimal mock resembling a DecoratedFunctionTool."""
        tool = MagicMock()
        tool.tool_name = name
        tool._tool_func = MagicMock(return_value=return_value)
        return tool

    def test_visual_tools_are_patched(self):
        from app.voice.tool_result_hook import patch_tools_for_voice, VISUAL_TOOLS

        tools = [self._make_fake_tool(name) for name in VISUAL_TOOLS]
        q = queue.Queue()
        patched = patch_tools_for_voice(tools, q)

        assert len(patched) == len(tools)
        for orig, pat in zip(tools, patched):
            # Patched tool should NOT be the same object (copy.copy)
            assert pat is not orig
            # But should share the same tool_name
            assert pat.tool_name == orig.tool_name

    def test_non_visual_tools_are_not_patched(self):
        from app.voice.tool_result_hook import patch_tools_for_voice

        tool = self._make_fake_tool("memory_read")
        q = queue.Queue()
        patched = patch_tools_for_voice([tool], q)

        assert patched[0] is tool  # Same object, not a copy

    def test_patched_tool_captures_result(self):
        from app.voice.tool_result_hook import patch_tools_for_voice

        result_json = json.dumps({"cards": [{"name": "The Fool"}]})
        tool = self._make_fake_tool("draw_cards", return_value=result_json)
        q = queue.Queue()
        patched = patch_tools_for_voice([tool], q)

        # Call the patched tool
        ret = patched[0]._tool_func()
        assert ret == result_json  # Return value preserved

        # Result should be in the queue
        assert not q.empty()
        captured = q.get_nowait()
        assert captured["tool_name"] == "draw_cards"
        assert captured["data"]["cards"][0]["name"] == "The Fool"

    def test_patched_tool_handles_dict_result(self):
        from app.voice.tool_result_hook import patch_tools_for_voice

        tool = self._make_fake_tool("get_natal_chart")
        tool._tool_func = MagicMock(return_value={"sun": "Aries"})
        q = queue.Queue()
        patched = patch_tools_for_voice([tool], q)

        patched[0]._tool_func()
        captured = q.get_nowait()
        assert captured["data"]["sun"] == "Aries"

    def test_patched_tool_handles_unparseable_result(self):
        from app.voice.tool_result_hook import patch_tools_for_voice

        tool = self._make_fake_tool("draw_cards", return_value="not json at all")
        q = queue.Queue()
        patched = patch_tools_for_voice([tool], q)

        ret = patched[0]._tool_func()
        assert ret == "not json at all"  # Still returns original
        assert q.empty()  # But nothing captured

    def test_original_tool_unchanged_after_patch(self):
        from app.voice.tool_result_hook import patch_tools_for_voice

        original_func = MagicMock(return_value='{"ok": true}')
        tool = self._make_fake_tool("draw_cards")
        tool._tool_func = original_func
        q = queue.Queue()

        patch_tools_for_voice([tool], q)

        # Original tool's _tool_func should NOT have been replaced
        assert tool._tool_func is original_func

    def test_mixed_tools_only_visual_patched(self):
        from app.voice.tool_result_hook import patch_tools_for_voice, VISUAL_TOOLS

        visual = self._make_fake_tool("draw_cards")
        non_visual = self._make_fake_tool("kb_search")
        q = queue.Queue()

        patched = patch_tools_for_voice([visual, non_visual], q)

        assert patched[0] is not visual  # Patched copy
        assert patched[1] is non_visual  # Same object


# ═══════════════════════════════════════════════════════════════════════════════
# ws_handler — _safe_send
# ═══════════════════════════════════════════════════════════════════════════════

class TestSafeSend:
    """Test the _safe_send helper for WebSocket resilience."""

    @pytest.mark.asyncio
    async def test_safe_send_connected(self):
        from app.voice.ws_handler import _safe_send

        ws = AsyncMock()
        ws.client_state = WebSocketState.CONNECTED
        ws.send_json = AsyncMock()

        result = await _safe_send(ws, {"type": "started"})
        assert result is True
        ws.send_json.assert_awaited_once_with({"type": "started"})

    @pytest.mark.asyncio
    async def test_safe_send_disconnected(self):
        from app.voice.ws_handler import _safe_send

        ws = AsyncMock()
        ws.client_state = WebSocketState.DISCONNECTED

        result = await _safe_send(ws, {"type": "started"})
        assert result is False

    @pytest.mark.asyncio
    async def test_safe_send_exception(self):
        from app.voice.ws_handler import _safe_send

        ws = AsyncMock()
        ws.client_state = WebSocketState.CONNECTED
        ws.send_json = AsyncMock(side_effect=RuntimeError("broken pipe"))

        result = await _safe_send(ws, {"type": "audio"})
        assert result is False  # Swallows exception gracefully


# ═══════════════════════════════════════════════════════════════════════════════
# ws_handler — Protocol tests (mocked BidiAgent)
# ═══════════════════════════════════════════════════════════════════════════════

class TestVoiceWsProtocol:
    """Test the WebSocket voice protocol with a mocked BidiAgent."""

    @pytest.mark.asyncio
    async def test_rejects_non_start_message(self):
        """First message must be {"type": "start"}."""
        from app.voice.ws_handler import voice_ws_handler

        ws = AsyncMock()
        ws.accept = AsyncMock()
        ws.receive_text = AsyncMock(return_value=json.dumps({"type": "audio"}))
        ws.client_state = WebSocketState.CONNECTED
        ws.send_json = AsyncMock()
        ws.close = AsyncMock()

        await voice_ws_handler(ws)

        ws.accept.assert_awaited_once()
        # Should have sent error and closed
        ws.send_json.assert_any_await(
            {"type": "error", "message": "Expected start message"}
        )
        ws.close.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_handles_disconnect_gracefully(self):
        """WebSocketDisconnect should not raise."""
        from fastapi import WebSocketDisconnect
        from app.voice.ws_handler import voice_ws_handler

        ws = AsyncMock()
        ws.accept = AsyncMock()
        ws.receive_text = AsyncMock(side_effect=WebSocketDisconnect())
        ws.client_state = WebSocketState.CONNECTED
        ws.send_json = AsyncMock()

        # Should complete without exception
        await voice_ws_handler(ws)


# ═══════════════════════════════════════════════════════════════════════════════
# tool_result_hook — Thread safety
# ═══════════════════════════════════════════════════════════════════════════════

class TestToolResultThreadSafety:
    """Verify the thread-safe queue works across threads."""

    def test_queue_works_from_thread(self):
        """Simulate tools executing in worker threads (as Strands does)."""
        import threading
        from app.voice.tool_result_hook import patch_tools_for_voice

        tool = MagicMock()
        tool.tool_name = "draw_cards"
        tool._tool_func = MagicMock(return_value='{"cards": []}')

        q = queue.Queue()
        patched = patch_tools_for_voice([tool], q)

        # Call from a worker thread (like Strands does)
        errors = []

        def worker():
            try:
                patched[0]._tool_func()
            except Exception as e:
                errors.append(e)

        t = threading.Thread(target=worker)
        t.start()
        t.join(timeout=5)

        assert not errors, f"Thread raised: {errors}"
        assert not q.empty()
        captured = q.get_nowait()
        assert captured["tool_name"] == "draw_cards"


# ═══════════════════════════════════════════════════════════════════════════════
# BidiAgent creation — extended tests
# ═══════════════════════════════════════════════════════════════════════════════

class TestBidiAgentCreation:
    """Extended tests for BidiAgent factory."""

    def test_accepts_custom_tools(self):
        from app.voice.bidi_agent import create_bidi_agent

        custom_tools = [MagicMock(tool_name="fake_tool")]
        agent = create_bidi_agent(tools=custom_tools)
        assert agent is not None

    def test_accepts_persona_id(self):
        from app.voice.bidi_agent import create_bidi_agent

        agent = create_bidi_agent(persona_id="mystique")
        assert agent is not None

    def test_default_tools_match_all_tools(self):
        from app.voice.bidi_agent import create_bidi_agent
        from app.agent.astrovoice_agent import ALL_TOOLS

        agent = create_bidi_agent()
        assert len(agent.tool_names) == len(ALL_TOOLS)


# ═══════════════════════════════════════════════════════════════════════════════
# Visual tools coverage
# ═══════════════════════════════════════════════════════════════════════════════

class TestVisualToolsCoverage:
    """Verify VISUAL_TOOLS matches expected tools."""

    def test_visual_tools_are_subset_of_all_tools(self):
        from app.voice.tool_result_hook import VISUAL_TOOLS
        from app.agent.astrovoice_agent import ALL_TOOLS

        all_names = {getattr(t, "__name__", getattr(t, "tool_name", "")) for t in ALL_TOOLS}
        for name in VISUAL_TOOLS:
            assert name in all_names, (
                f"VISUAL_TOOLS contains '{name}' which is not in ALL_TOOLS"
            )

    def test_visual_tools_expected_set(self):
        from app.voice.tool_result_hook import VISUAL_TOOLS

        expected = {
            # Astrology
            "draw_cards", "get_natal_chart", "get_transits",
            "get_weekly_transits", "get_horoscope", "get_compatibility",
            # Voyance (added in Phase 1+)
            "calculate_numerology", "draw_runes", "draw_oracle", "channel_intuitive",
        }
        assert VISUAL_TOOLS == expected


# ═══════════════════════════════════════════════════════════════════════════════
# WebSocket route
# ═══════════════════════════════════════════════════════════════════════════════

class TestWebSocketRoute:
    """Verify /ws route is properly registered."""

    def test_ws_route_is_websocket(self):
        from app.main import app

        ws_routes = [r for r in app.routes if hasattr(r, "path") and r.path == "/ws"]
        assert len(ws_routes) == 1
        # WebSocket routes have a specific class
        route = ws_routes[0]
        assert "WebSocket" in type(route).__name__ or hasattr(route, "endpoint")
