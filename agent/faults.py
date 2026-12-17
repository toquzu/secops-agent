
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class FaultConfig:
    faults: set[str]
    tools: set[str]

    @classmethod
    def from_env(cls) -> "FaultConfig":
        faults = {
            item.strip().lower()
            for item in os.getenv("FAULTS", "").split(",")
            if item.strip()
        }

        tools = {
            item.strip()
            for item in os.getenv("FAULT_TOOLS", "").split(",")
            if item.strip()
        }

        allowed = {"timeout", "503", "429", "schema"}
        unknown = faults - allowed

        if unknown:
            raise ValueError(
                f"Unknown fault types: {', '.join(sorted(unknown))}"
            )

        return cls(faults=faults, tools=tools)

    def applies_to(self, tool_name: str) -> bool:
        return bool(self.faults) and (
            not self.tools or tool_name in self.tools
        )

    def enabled(self, fault_name: str, tool_name: str) -> bool:
        return (
            fault_name in self.faults
            and self.applies_to(tool_name)
        )


class InjectedFault(Exception):
    """Artificial error used only for reliability testing."""

    def __init__(self, fault_type: str):
        self.fault_type = fault_type
        super().__init__(f"Injected fault: {fault_type}")


def inject_fault(config: FaultConfig, tool_name: str) -> None:
    """Raise an artificial error when fault injection is enabled."""

    for fault_type in ("timeout", "503", "429"):
        if config.enabled(fault_type, tool_name):
            raise InjectedFault(fault_type)


def corrupt_schema(
    config: FaultConfig,
    tool_name: str,
    result: dict,
) -> dict:
    """Remove a required field to simulate an invalid tool response."""

    if not config.enabled("schema", tool_name):
        return result

    corrupted = dict(result)

    if corrupted:
        field_to_remove = next(iter(corrupted))
        corrupted.pop(field_to_remove)

    return corrupted
