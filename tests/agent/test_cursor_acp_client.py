"""Focused regressions for Cursor ACP first-class support."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from agent.copilot_acp_client import CursorACPClient
from agent.agent_runtime_helpers import create_openai_client


class _Agent:
    provider = "cursor-acp"

    def _client_log_context(self):
        return "test-context"


def test_cursor_acp_defaults_to_agent_acp(tmp_path):
    client = CursorACPClient(acp_cwd=str(tmp_path))

    assert client.api_key == "cursor-acp"
    assert client.base_url == "acp://cursor"
    assert client._acp_command == "agent"
    assert client._acp_args == ["acp"]


def test_cursor_acp_env_overrides(monkeypatch, tmp_path):
    monkeypatch.setenv("HERMES_CURSOR_ACP_COMMAND", "cursor-agent")
    monkeypatch.setenv("HERMES_CURSOR_ACP_ARGS", "acp --debug")

    client = CursorACPClient(acp_cwd=str(tmp_path))

    assert client._acp_command == "cursor-agent"
    assert client._acp_args == ["acp", "--debug"]


def test_create_openai_client_routes_cursor_acp_to_cursor_client(tmp_path):
    with patch("agent.copilot_acp_client.CursorACPClient") as mock_client:
        create_openai_client(
            _Agent(),
            {
                "api_key": "cursor-acp",
                "base_url": "acp://cursor",
                "command": "agent",
                "args": ["acp"],
            },
            reason="test",
            shared=False,
        )

    assert mock_client.call_args.kwargs["api_key"] == "cursor-acp"
    assert mock_client.call_args.kwargs["base_url"] == "acp://cursor"
    assert mock_client.call_args.kwargs["command"] == "agent"
    assert mock_client.call_args.kwargs["args"] == ["acp"]


def test_cursor_acp_missing_command_error_mentions_cursor(tmp_path):
    client = CursorACPClient(acp_command="definitely-missing-cursor", acp_cwd=str(tmp_path))

    with patch("agent.copilot_acp_client.subprocess.Popen", side_effect=FileNotFoundError):
        with pytest.raises(RuntimeError, match="Cursor ACP command"):
            client._run_prompt("hello", timeout_seconds=1)
