
import pytest

from agent.approval import auto_approve, auto_deny
from agent.faults import FaultConfig
from agent.tool_executor import ToolExecutor
from agent.tool_registry import ToolRegistry


@pytest.fixture
def registry():
    result = ToolRegistry()
    result.load()
    return result


@pytest.mark.asyncio
async def test_ticket_is_denied_without_approval(registry):
    calls = []

    async def create_ticket(**kwargs):
        calls.append(kwargs)
        return {
            "ticket_id": "SEC-TEST",
            "status": "open",
            "created": True,
        }

    executor = ToolExecutor(
        registry,
        {"create_ticket": create_ticket},
        FaultConfig(faults=set(), tools=set()),
    )

    result = await executor.execute(
        "create_ticket",
        {
            "title": "Test incident",
            "severity": "high",
            "asset": "PC-01",
            "description": "Suspicious activity detected.",
        },
        approver=auto_deny,
    )

    assert "error" in result
    assert len(calls) == 0


@pytest.mark.asyncio
async def test_ticket_runs_after_approval(registry):
    calls = []

    async def create_ticket(**kwargs):
        calls.append(kwargs)
        return {
            "ticket_id": "SEC-TEST",
            "status": "open",
            "created": True,
        }

    executor = ToolExecutor(
        registry,
        {"create_ticket": create_ticket},
        FaultConfig(faults=set(), tools=set()),
    )

    result = await executor.execute(
        "create_ticket",
        {
            "title": "Test incident",
            "severity": "high",
            "asset": "PC-01",
            "description": "Suspicious activity detected.",
        },
        approver=auto_approve,
    )

    assert result["result"]["created"] is True
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_invalid_ticket_arguments_are_rejected(registry):
    calls = []

    async def create_ticket(**kwargs):
        calls.append(kwargs)
        return {
            "ticket_id": "SEC-TEST",
            "status": "open",
            "created": True,
        }

    executor = ToolExecutor(
        registry,
        {"create_ticket": create_ticket},
        FaultConfig(faults=set(), tools=set()),
    )

    result = await executor.execute(
        "create_ticket",
        {
            "title": "X",
            "severity": "unknown",
            "asset": "PC-01",
            "description": "Short",
        },
        approver=auto_approve,
    )

    assert "error" in result
    assert len(calls) == 0
