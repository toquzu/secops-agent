
import pytest

from agent.budget import AgentLimits, StopReason
from agent.llm import LLMResponse
from agent.loop import AgentLoop
from agent.tool_registry import ToolRegistry


class FakeLLM:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    async def chat(self, messages, tools=None, max_tokens=4096):
        self.calls += 1
        return self.responses.pop(0)


class FakeExecutor:
    async def execute(self, *args, **kwargs):
        return {"result": "ok"}


def make_response(content="Test answer", tool_calls=None):
    return LLMResponse(
        content=content,
        tool_calls=tool_calls or [],
        prompt_tokens=10,
        completion_tokens=5,
        finish_reason="stop",
    )


@pytest.mark.asyncio
async def test_agent_returns_final_answer():
    llm = FakeLLM([
        make_response("SQL Injection is a security vulnerability.")
    ])

    registry = ToolRegistry()
    registry.load()

    agent = AgentLoop(
        llm=llm,
        registry=registry,
        executor=FakeExecutor(),
        system_prompt="Test system prompt",
    )

    result = await agent.run("What is SQL Injection?")

    assert result["answer"] == "SQL Injection is a security vulnerability."
    assert result["stop_reason"] == StopReason.FINAL_ANSWER.value
    assert result["steps_used"] == 1
    assert result["tokens_used"] == 15
    assert llm.calls == 1


@pytest.mark.asyncio
async def test_agent_stops_at_max_steps():
    llm = FakeLLM([
        make_response(
            content="",
            tool_calls=[
                {
                    "id": "call_1",
                    "name": "search_corpus",
                    "arguments": '{"query": "SQL Injection"}',
                }
            ],
        ),
        make_response("Final answer"),
    ])

    registry = ToolRegistry()
    registry.load()

    limits = AgentLimits(
        max_steps=1,
        max_tokens_per_request=4096,
        tool_timeout_s=30,
        request_timeout_s=180,
    )

    agent = AgentLoop(
        llm=llm,
        registry=registry,
        executor=FakeExecutor(),
        system_prompt="Test system prompt",
        limits=limits,
    )

    result = await agent.run("Find SQL Injection information")

    assert result["stop_reason"] == StopReason.MAX_STEPS.value
    assert result["steps_used"] == 1
    assert llm.calls == 1

@pytest.mark.asyncio
async def test_agent_stops_at_token_budget():
    llm = FakeLLM([
        make_response("This answer should not be accepted.")
    ])

    registry = ToolRegistry()
    registry.load()

    limits = AgentLimits(
        max_steps=5,
        max_tokens_per_request=10,
        tool_timeout_s=30,
        request_timeout_s=180,
    )

    agent = AgentLoop(
        llm=llm,
        registry=registry,
        executor=FakeExecutor(),
        system_prompt="Test system prompt",
        limits=limits,
    )

    result = await agent.run("Explain SQL Injection")

    assert result["stop_reason"] == StopReason.TOKEN_BUDGET.value
    assert result["tokens_used"] == 15
    assert llm.calls == 1