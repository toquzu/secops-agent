
"""Command-line entry point for SecOps Agent."""

import asyncio

from dotenv import load_dotenv

from agent.approval import cli_approver
from agent.budget import AgentLimits
from agent.faults import FaultConfig
from agent.handlers import close_handlers, create_ticket, search_corpus
from agent.llm import LocalLLM
from agent.loop import AgentLoop
from agent.tool_executor import ToolExecutor
from agent.tool_registry import ToolRegistry
from prompts_loader import load_system_prompt


async def main():
    load_dotenv()

    registry = ToolRegistry()
    registry.load()

    handlers = {
        "search_corpus": search_corpus,
        "create_ticket": create_ticket,
    }

    executor = ToolExecutor(
        registry=registry,
        handlers=handlers,
        fault_config=FaultConfig.from_env(),
    )

    llm = LocalLLM()

    agent = AgentLoop(
        llm=llm,
        registry=registry,
        executor=executor,
        system_prompt=load_system_prompt(),
        approver=cli_approver,
        limits=AgentLimits.from_env(),
    )

    print("=" * 50)
    print("SECOPS AGENT")
    print("Local Cybersecurity Intelligence Assistant")
    print("Type 'exit' to quit.")
    print("=" * 50)

    try:
        while True:
            try:
                user_message = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting...")
                break

            if user_message.lower() in {"exit", "quit"}:
                break

            if not user_message:
                continue

            result = await agent.run(user_message)

            print("\nSecOps Agent:")
            print(result["answer"])
            print(f"\nStop reason: {result['stop_reason']}")
            print(f"Steps: {result['steps_used']}")
            print(f"Tokens: {result['tokens_used']}")
            print(f"Request ID: {result['request_id']}")

    finally:
        close_handlers()
        await llm.close()


if __name__ == "__main__":
    asyncio.run(main())
