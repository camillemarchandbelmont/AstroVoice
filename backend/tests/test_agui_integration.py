"""Integration test for AG-UI SSE endpoint with tool calling.

Tests the full AG-UI → StrandsAgent → Bedrock → Tool execution flow.
Requires the backend to be running on port 8000.
"""

import json
import uuid

import httpx
import pytest


BASE_URL = "http://127.0.0.1:8000"


def _make_agui_payload(content: str) -> dict:
    """Build a valid RunAgentInput payload for AG-UI."""
    return {
        "threadId": str(uuid.uuid4()),
        "runId": str(uuid.uuid4()),
        "state": {},
        "messages": [
            {
                "id": str(uuid.uuid4()),
                "role": "user",
                "content": content,
            }
        ],
        "tools": [],
        "context": [],
        "forwardedProps": {},
    }


def _parse_sse_events(response: httpx.Response) -> list[dict]:
    """Parse SSE event stream into a list of typed event dicts."""
    events = []
    for line in response.iter_lines():
        if line.startswith("data:"):
            raw = line[5:].strip()
            if raw:
                events.append(json.loads(raw))
    return events


@pytest.fixture
def agui_client():
    """HTTPX client with long timeout for Bedrock calls."""
    with httpx.Client(base_url=BASE_URL, timeout=180) as client:
        yield client


class TestHealthEndpoint:
    """Verify the /ping health check."""

    @pytest.mark.integration
    def test_ping_returns_healthy(self, agui_client):
        resp = agui_client.get("/ping")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"


class TestAGUIEventStream:
    """Test the AG-UI SSE event stream protocol."""

    @pytest.mark.integration
    def test_simple_message_produces_sse_events(self, agui_client):
        """A basic greeting should produce RUN_STARTED, TEXT_MESSAGE_*, RUN_FINISHED."""
        payload = _make_agui_payload("Bonjour ASTRA, comment vas-tu ?")

        with agui_client.stream("POST", "/", json=payload) as resp:
            assert resp.status_code == 200
            events = _parse_sse_events(resp)

        event_types = [e.get("type") for e in events]

        assert "RUN_STARTED" in event_types, f"Missing RUN_STARTED. Events: {event_types}"
        assert "TEXT_MESSAGE_START" in event_types, f"Missing TEXT_MESSAGE_START. Events: {event_types}"
        assert "TEXT_MESSAGE_CONTENT" in event_types, f"Missing content. Events: {event_types}"
        assert "RUN_FINISHED" in event_types or "TEXT_MESSAGE_END" in event_types

    @pytest.mark.integration
    def test_text_content_is_not_empty(self, agui_client):
        """The assistant should respond with non-empty text."""
        payload = _make_agui_payload("Dis-moi un mot")

        with agui_client.stream("POST", "/", json=payload) as resp:
            events = _parse_sse_events(resp)

        content_deltas = [
            e.get("delta", "")
            for e in events
            if e.get("type") == "TEXT_MESSAGE_CONTENT"
        ]
        full_text = "".join(content_deltas)
        assert len(full_text) > 0, "Agent returned empty text"

    @pytest.mark.integration
    def test_event_fields_camel_case(self, agui_client):
        """AG-UI protocol requires camelCase: threadId, runId, messageId."""
        payload = _make_agui_payload("Test")

        with agui_client.stream("POST", "/", json=payload) as resp:
            events = _parse_sse_events(resp)

        for event in events:
            # Should never contain snake_case AG-UI fields
            assert "thread_id" not in event, f"Found snake_case: {event}"
            assert "run_id" not in event, f"Found snake_case: {event}"
            assert "message_id" not in event, f"Found snake_case: {event}"


class TestToolCallingViaAGUI:
    """Test that tool calling works end-to-end via AG-UI SSE.

    These tests require:
    - Backend running with astro tools registered
    - Valid AWS credentials for Bedrock
    - Network access for geocoding
    """

    @pytest.mark.integration
    @pytest.mark.network
    @pytest.mark.slow
    def test_natal_chart_triggers_tool_call(self, agui_client):
        """Asking for a natal chart should trigger TOOL_CALL_START event."""
        payload = _make_agui_payload(
            "Calcule mon thème natal. Je suis né le 15/03/1990 à 14h30 à Paris."
        )

        with agui_client.stream("POST", "/", json=payload) as resp:
            assert resp.status_code == 200
            events = _parse_sse_events(resp)

        event_types = [e.get("type") for e in events]

        # The agent should have called the get_natal_chart tool
        assert "TOOL_CALL_START" in event_types, (
            f"Expected TOOL_CALL_START for natal chart request. "
            f"Event types received: {event_types}"
        )

        # Find the tool call event and verify tool name
        tool_starts = [e for e in events if e.get("type") == "TOOL_CALL_START"]
        tool_names = [e.get("toolCallName", "") for e in tool_starts]
        assert any("natal_chart" in name for name in tool_names), (
            f"Expected get_natal_chart tool call, got: {tool_names}"
        )

    @pytest.mark.integration
    @pytest.mark.network
    @pytest.mark.slow
    def test_horoscope_triggers_tool_call(self, agui_client):
        """Asking for a horoscope should trigger get_horoscope tool."""
        payload = _make_agui_payload(
            "Quel est l'horoscope du jour pour le Lion ?"
        )

        with agui_client.stream("POST", "/", json=payload) as resp:
            events = _parse_sse_events(resp)

        event_types = [e.get("type") for e in events]

        assert "TOOL_CALL_START" in event_types, (
            f"Expected TOOL_CALL_START for horoscope request. "
            f"Event types: {event_types}"
        )

    @pytest.mark.integration
    @pytest.mark.network
    @pytest.mark.slow
    def test_tool_call_has_result(self, agui_client):
        """After a tool call, there should be a text response interpreting the result."""
        payload = _make_agui_payload(
            "Donne-moi l'horoscope de la semaine pour le Scorpion."
        )

        with agui_client.stream("POST", "/", json=payload) as resp:
            events = _parse_sse_events(resp)

        event_types = [e.get("type") for e in events]

        # After tool call, agent should produce text interpretation
        has_tool_call = "TOOL_CALL_START" in event_types
        has_text_after = "TEXT_MESSAGE_CONTENT" in event_types

        if has_tool_call:
            assert has_text_after, (
                "Tool was called but no text interpretation followed"
            )

    @pytest.mark.integration
    @pytest.mark.network
    @pytest.mark.slow
    def test_full_flow_no_run_error(self, agui_client):
        """A natal chart request should complete without RUN_ERROR."""
        payload = _make_agui_payload(
            "Je suis née le 22/06/1985 à Marseille vers 8h du matin. "
            "Peux-tu calculer mon thème natal ?"
        )

        with agui_client.stream("POST", "/", json=payload) as resp:
            events = _parse_sse_events(resp)

        event_types = [e.get("type") for e in events]

        assert "RUN_ERROR" not in event_types, (
            f"Run produced an error. Error events: "
            f"{[e for e in events if e.get('type') == 'RUN_ERROR']}"
        )
