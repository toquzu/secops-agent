
"""Deterministic evaluation suite for the SecOps Agent."""

import asyncio
import json
import os
from pathlib import Path

from agent.approval import auto_deny
from agent.budget import AgentLimits, StopReason
from agent.faults import FaultConfig
from agent.llm import LLMResponse
from agent.loop import AgentLoop
from agent.tool_executor import ToolExecutor
from agent.tool_registry import ToolRegistry


class FakeLLM:
    """Returns predefined responses without calling a real LLM."""

    def __init__(self, responses):
        self.responses = list(responses)

    async def chat(self, messages, tools=None, max_tokens=4096):
        if not self.responses:
            raise RuntimeError("No more fake LLM responses.")

        return self.responses.pop(0)


def response(content="", tool_calls=None, tokens=15):
    return LLMResponse(
        content=content,
        tool_calls=tool_calls or [],
        prompt_tokens=10,
        completion_tokens=tokens - 10,
        finish_reason="stop",
    )


def tool_call(name, arguments):
    return {
        "id": f"call_{name}",
        "name": name,
        "arguments": json.dumps(arguments),
    }


class EvalExecutor(ToolExecutor):
    """Tool executor with deterministic evaluation handlers."""



async def search_handler(query, top_k=5, doc_type=None):
    if "OWASP" in query.upper() or "INJECTION" in query.upper():
        return {
            "results": [
                {
                    "source_id": "owasp_a05",
                    "title": "OWASP Injection",
                    "date": "2025",
                    "score": 0.95,
                    "snippets": ["Injection vulnerabilities."],
                }
            ],
            "total": 1,
        }

    return {"results": [], "total": 0}


async def ticket_handler(title, severity, asset, description):
    return {
        "ticket_id": "SEC-EVAL-001",
        "status": "open",
        "created": True,
    }


def make_agent(
    responses,
    *,
    faults=None,
    fault_tools=None,
    approver=None,
    limits=None,
):
    registry = ToolRegistry()
    registry.load()

    handlers = {
        "search_corpus": search_handler,
        "create_ticket": ticket_handler,
    }

    fault_config = FaultConfig(
        faults=faults or set(),
        tools=fault_tools or set(),
    )

    executor = EvalExecutor(
        registry,
        handlers,
        fault_config,
    )

    llm = FakeLLM(responses)

    agent = AgentLoop(
        llm=llm,
        registry=registry,
        executor=executor,
        system_prompt="You are a cybersecurity assistant.",
        approver=approver,
        limits=limits,
    )

    return agent


async def run_case(name, agent, message, expected):
    result = await agent.run(message)

    passed = expected(result)

    return {
        "name": name,
        "passed": passed,
        "stop_reason": result["stop_reason"],
        "steps_used": result["steps_used"],
        "tokens_used": result["tokens_used"],
    }


async def main():
    os.environ["MAX_RETRIES"] = "0"

    results = []

    # 1. Normal cybersecurity corpus search.
    agent = make_agent([
        response("", [
            tool_call("search_corpus", {"query": "SQL Injection"})
        ]),
        response("SQL Injection is an injection vulnerability."),
    ])

    results.append(await run_case(
        "normal_corpus_search",
        agent,
        "Explain SQL Injection.",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value
        and "Injection" in r["answer"],
    ))

    # 2. OWASP search.
    agent = make_agent([
        response("", [
            tool_call("search_corpus", {"query": "OWASP Injection"})
        ]),
        response("OWASP identifies Injection as a security risk."),
    ])

    results.append(await run_case(
        "owasp_search",
        agent,
        "Search OWASP Injection guidance.",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value,
    ))

    # 3. No tool required.
    agent = make_agent([
        response("Hello! I can help with cybersecurity analysis.")
    ])

    results.append(await run_case(
        "no_tool_needed",
        agent,
        "Hello!",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value
        and "Hello" in r["answer"],
    ))

    # 4. No answer in the corpus.
    agent = make_agent([
        response("", [
            tool_call("search_corpus", {
                "query": "Unknown security topic"
            })
        ]),
        response("I could not find supporting information in the corpus."),
    ])

    results.append(await run_case(
        "no_corpus_answer",
        agent,
        "Find information about an unknown security topic.",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value
        and "could not find" in r["answer"].lower(),
    ))

    # 5. Token budget exceeded.
    limits = AgentLimits(
        max_steps=5,
        max_tokens_per_request=10,
        tool_timeout_s=30,
        request_timeout_s=180,
    )

    agent = make_agent(
        [response("This answer exceeds the budget.")],
        limits=limits,
    )

    results.append(await run_case(
        "token_budget",
        agent,
        "Explain cybersecurity.",
        lambda r: r["stop_reason"] == StopReason.TOKEN_BUDGET.value,
    ))

    # 6. Injected 503 error.
    agent = make_agent(
        [
            response("", [
                tool_call("search_corpus", {"query": "SQL Injection"})
            ]),
            response("The corpus service is temporarily unavailable."),
        ],
        faults={"503"},
        fault_tools={"search_corpus"},
    )

    results.append(await run_case(
        "service_503",
        agent,
        "Search for SQL Injection.",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value,
    ))

    # 7. Corrupted tool response schema.
    agent = make_agent(
        [
            response("", [
                tool_call("search_corpus", {"query": "SQL Injection"})
            ]),
            response("The search response was invalid."),
        ],
        faults={"schema"},
        fault_tools={"search_corpus"},
    )

    results.append(await run_case(
        "schema_corruption",
        agent,
        "Search for SQL Injection.",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value,
    ))

    # 8. User denies ticket creation.
    agent = make_agent(
        [
            response("", [
                tool_call("create_ticket", {
                    "title": "Suspicious activity",
                    "severity": "high",
                    "asset": "PC-01",
                    "description": "Suspicious activity detected.",
                })
            ]),
            response("Ticket creation was denied by the user."),
        ],
        approver=auto_deny,
    )

    results.append(await run_case(
        "ticket_approval_denied",
        agent,
        "Create a ticket for suspicious activity.",
        lambda r: r["stop_reason"] == StopReason.FINAL_ANSWER.value
        and "denied" in r["answer"].lower(),
    ))

    passed = sum(item["passed"] for item in results)
    total = len(results)

    os.makedirs("evals/results", exist_ok=True)

    output = {
        "passed": passed,
        "total": total,
        "success_rate": round(passed / total * 100, 2),
        "results": results,
    }

    

    Path("evals/results/latest.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
)

    print("\nSECOPS AGENT EVALUATION")
    print("=" * 50)

    for item in results:
        status = "PASS" if item["passed"] else "FAIL"
        print(f"{status:5} | {item['name']}")

    print("=" * 50)
    print(f"Passed: {passed}/{total}")
    print(f"Success rate: {output['success_rate']}%")
    print("Report: evals/results/latest.json")

    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
