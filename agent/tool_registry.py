
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel

from tools.schemas import (
    CreateTicketArgs,
    SearchCorpusArgs,
)

ARGUMENT_MODELS: dict[str, type[BaseModel]] = {
    "SearchCorpusArgs": SearchCorpusArgs,
    "CreateTicketArgs": CreateTicketArgs,
}


@dataclass
class ToolDefinition:
    name: str
    version: int
    description: str
    side_effect: bool
    idempotent: bool
    requires_approval: bool
    argument_model: type[BaseModel]

    def openai_schema(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.argument_model.model_json_schema(),
            },
        }


class ToolRegistry:
    def __init__(
        self,
        tools_dir: str | Path = "prompts/tools",
    ):
        self.tools_dir = Path(tools_dir)
        self.tools: dict[str, ToolDefinition] = {}

    def load(self) -> None:
        """Load all versioned YAML tool definitions."""

        self.tools.clear()

        if not self.tools_dir.exists():
            raise FileNotFoundError(
                f"Tools directory not found: {self.tools_dir}"
            )

        for path in sorted(self.tools_dir.glob("*.v*.yaml")):
            with path.open("r", encoding="utf-8") as file:
                data = yaml.safe_load(file)

            if not isinstance(data, dict):
                raise TypeError(f"Invalid YAML file: {path}")

            name = data.get("name")
            version = data.get("version")
            model_name = data.get("arguments", {}).get("model")

            if not name or not isinstance(version, int):
                raise ValueError(f"Missing name or version in {path}")

            if name in self.tools:
                raise ValueError(
                    f"Duplicate tool definition: {name}"
                )

            if not model_name or model_name not in ARGUMENT_MODELS:
                raise ValueError(
                    f"Unknown argument model in {path}: {model_name}"
                )

            self.tools[name] = ToolDefinition(
                name=name,
                version=version,
                description=str(data.get("description", "")).strip(),
                side_effect=bool(data.get("side_effect", False)),
                idempotent=bool(data.get("idempotent", False)),
                requires_approval=bool(
                    data.get("requires_approval", False)
                ),
                argument_model=ARGUMENT_MODELS[model_name],
            )

    def get(self, name: str) -> ToolDefinition:
        if name not in self.tools:
            raise KeyError(f"Unknown tool: {name}")

        return self.tools[name]

    def openai_tools(self) -> list[dict[str, Any]]:
        return [
            definition.openai_schema()
            for definition in self.tools.values()
        ]
