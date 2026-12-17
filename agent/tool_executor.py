
import asyncio
import json
import time
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel, ValidationError

from agent.approval import Approver, request_approval
from agent.faults import (
    FaultConfig,
    InjectedFault,
    corrupt_schema,
    inject_fault,
)
from agent.retry import run_with_retry
from agent.tool_registry import ToolRegistry
from tools.schemas import (
    CreateTicketResult,
    SearchCorpusResult,
)

ToolHandler = Callable[..., Awaitable[dict[str, Any]]]


RESULT_MODELS: dict[str, type[BaseModel]] = {
    "search_corpus": SearchCorpusResult,
    "create_ticket": CreateTicketResult,
}


class ToolExecutor:
    def __init__(
        self,
        registry: ToolRegistry,
        handlers: dict[str, ToolHandler],
        fault_config: FaultConfig | None = None,
    ):
        self.registry = registry
        self.handlers = handlers
        self.fault_config = fault_config or FaultConfig(
            faults=set(),
            tools=set(),
        )

    async def execute(
        self,
        name: str,
        raw_arguments: str | dict[str, Any],
        *,
        approver: Approver | None = None,
        trace: Any = None,
    ) -> dict[str, Any]:
        started = time.monotonic()
        retries = 0
        status = "error"
        fault = None

        def record(result: dict[str, Any]) -> dict[str, Any]:
            if trace is not None:
                trace.add_tool_call({
                    "name": name,
                    "arguments": arguments_for_trace,
                    "duration_s": round(
                        time.monotonic() - started, 3
                    ),
                    "status": status,
                    "retries": retries,
                    "fault": fault,
                })
            return result

        arguments_for_trace: Any = raw_arguments

        try:
            definition = self.registry.get(name)

            if name not in self.handlers:
                raise ValueError(f"No handler registered for: {name}")

            if isinstance(raw_arguments, str):
                arguments = json.loads(raw_arguments)
            else:
                arguments = raw_arguments

            if not isinstance(arguments, dict):
                raise TypeError("Tool arguments must be a JSON object.")

            arguments_for_trace = arguments

            validated_args = definition.argument_model.model_validate(
                arguments
            )

            if definition.side_effect:
                if not definition.requires_approval:
                    raise PermissionError(
                        "Side-effect tool has no approval requirement."
                    )

                approved = request_approval(
                    f"Tool: {name}\nArguments: "
                    f"{validated_args.model_dump_json(indent=2)}",
                    approver,
                )

                if not approved:
                    status = "denied"
                    return record({
                        "error": "Operation denied: human approval required."
                    })

            result_model = RESULT_MODELS.get(name)

            if result_model is None:
                raise ValueError(
                    f"No result schema registered for: {name}"
                )

            handler = self.handlers[name]

            async def operation() -> dict[str, Any]:
                inject_fault(self.fault_config, name)

                result = await asyncio.wait_for(
                    handler(**validated_args.model_dump()),
                    timeout=float(
                        __import__("os").getenv(
                            "TOOL_TIMEOUT_S", "30"
                        )
                    ),
                )

                return corrupt_schema(
                    self.fault_config,
                    name,
                    result,
                )

            result, retries = await run_with_retry(
                operation,
                idempotent=definition.idempotent,
                side_effect=definition.side_effect,
            )

            try:
                validated_result = result_model.model_validate(result)
            except ValidationError as exc:
                fault = "schema_mismatch"
                raise ValueError(
                    f"Tool output schema mismatch: {exc}"
                ) from exc

            status = "success"
            return record({
                "result": validated_result.model_dump()
            })

        except InjectedFault as exc:
            fault = exc.fault_type
            status = "error"
            return record({
                "error": f"Tool failed: {exc}"
            })

        except asyncio.TimeoutError:
            fault = "timeout"
            status = "error"
            return record({
                "error": "Tool execution timed out."
            })

        except (ValidationError, json.JSONDecodeError, ValueError,
                KeyError, PermissionError) as exc:
            status = "error"
            return record({
                "error": f"Tool execution error: {exc}"
            })

        except Exception as exc:  # noqa: BLE001
            status = "error"
            return record({
                "error": f"Tool execution failed: {exc}"
            })
