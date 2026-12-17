
"""Main agent loop for local cybersecurity operations."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from agent.approval import Approver
from agent.budget import AgentLimits, RequestBudget, StopReason
from agent.llm import LocalLLM
from agent.router import allowed_tool_names
from agent.tool_executor import ToolExecutor
from agent.tool_registry import ToolRegistry
from agent.trace import Trace


class AgentLoop:
    def __init__(
        self,
        llm: LocalLLM,
        registry: ToolRegistry,
        executor: ToolExecutor,
        system_prompt: str,
        approver: Approver | None = None,
        limits: AgentLimits | None = None,
    ):
        self.llm = llm
        self.registry = registry
        self.executor = executor
        self.system_prompt = system_prompt
        self.approver = approver
        self.limits = limits or AgentLimits.from_env()
        self.limits.validate()

    async def run(self, user_message: str) -> dict[str, Any]:
        budget = RequestBudget(self.limits)
        trace = Trace()

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message},
        ]

        stop_reason = StopReason.ERROR
        answer = ""

        try:
            while budget.can_continue():
                budget.add_step()

                allowed_names = set(allowed_tool_names(user_message))

                available_tools = [
                    tool
                    for tool in self.registry.openai_tools()
                    if tool["function"]["name"] in allowed_names
                ] or None

                response = await asyncio.wait_for(
                    self.llm.chat(
                        messages,
                        tools=available_tools,
                        max_tokens=self.limits.max_tokens_per_request,
                    ),
                    timeout=self.limits.request_timeout_s,
                )

                used_tokens = (
                    response.prompt_tokens
                    + response.completion_tokens
                )

                budget.add_tokens(used_tokens)
                trace.add_tokens(used_tokens)

                trace.add_step({
                    "step": budget.steps_used,
                    "tool_calls": len(response.tool_calls),
                    "tokens": used_tokens,
                    "finish_reason": response.finish_reason,
                })

                if budget.tokens_used >= self.limits.max_tokens_per_request:
                    stop_reason = StopReason.TOKEN_BUDGET
                    answer = "Token budget reached. The response was not accepted."
                    break

                if not response.tool_calls:
                    answer = response.content or ""
                    stop_reason = StopReason.FINAL_ANSWER
                    break

                messages.append({
                    "role": "assistant",
                    "content": response.content,
                    "tool_calls": [
                        {
                            "id": call["id"],
                            "type": "function",
                            "function": {
                                "name": call["name"],
                                "arguments": call["arguments"],
                            },
                        }
                        for call in response.tool_calls
                    ],
                })

                
                for call in response.tool_calls:
                    result = await self.executor.execute(
                        call["name"],
                        call["arguments"],
                        approver=self.approver,
                        trace=trace,
                    )

                    

                    messages.append({
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": json.dumps(
                            result,
                            ensure_ascii=False,
                        ),
                    })


            else:
                stop_reason = (
                    budget.stop_reason() or StopReason.ERROR
                )

            if not answer:
                answer = (
                    "Agent stopped: "
                    f"{stop_reason.value}. "
                    "Execution limit reached."
                )

        except asyncio.TimeoutError:
            stop_reason = StopReason.REQUEST_TIMEOUT
            answer = "Request execution timed out."

        except Exception as exc:  # noqa: BLE001
            stop_reason = StopReason.ERROR
            answer = f"Agent error: {exc}"

        trace.finish(stop_reason.value)

        return {
            "answer": answer,
            "stop_reason": stop_reason.value,
            "steps_used": budget.steps_used,
            "tokens_used": budget.tokens_used,
            "request_id": trace.request_id,
        }
