"""Tests for voice BidiAgent configuration."""

import pytest


def test_create_bidi_agent_returns_bidi_agent():
    from app.voice.bidi_agent import create_bidi_agent

    agent = create_bidi_agent()
    assert agent is not None
    assert hasattr(agent, "start")
    assert hasattr(agent, "send")
    assert hasattr(agent, "receive")
    assert hasattr(agent, "stop")


def test_bidi_agent_has_all_tools():
    from app.voice.bidi_agent import create_bidi_agent

    agent = create_bidi_agent()
    tool_names = agent.tool_names
    assert "get_natal_chart" in tool_names
    assert "draw_cards" in tool_names
    assert "calculate_numerology" in tool_names
    assert "draw_runes" in tool_names
    assert "draw_oracle" in tool_names
    assert "channel_intuitive" in tool_names
    assert "memory_read" in tool_names
    assert "memory_write" in tool_names
    assert "kb_search" in tool_names
    assert len(tool_names) == 13
