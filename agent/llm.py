
import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv
from openai import AsyncOpenAI


@dataclass
class LLMResponse:
    content: str | None
    tool_calls: list[dict[str, Any]]
    prompt_tokens: int
    completion_tokens: int
    finish_reason: str | None


class LocalLLM:
    def __init__(self):
        load_dotenv()

        self.model = os.getenv(
            "LLM_MODEL",
            "qwen2.5:7b-instruct",
        )

        self.client = AsyncOpenAI(
            base_url=os.getenv(
                "LLM_BASE_URL",
                "http://127.0.0.1:11434/v1",
            ),
            api_key=os.getenv("LLM_API_KEY", "ollama"),
            timeout=float(os.getenv("REQUEST_TIMEOUT_S", "180")),
        )

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        """Send a request to the local model."""

        arguments: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
        }

        if tools:
            arguments["tools"] = tools
            arguments["tool_choice"] = "auto"

        response = await self.client.chat.completions.create(
            **arguments
        )

        choice = response.choices[0]
        message = choice.message

        tool_calls = []

        for call in message.tool_calls or []:
            tool_calls.append({
                "id": call.id,
                "name": call.function.name,
                "arguments": call.function.arguments,
            })

        usage = response.usage

        return LLMResponse(
            content=message.content,
            tool_calls=tool_calls,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            finish_reason=choice.finish_reason,
        )

    async def close(self) -> None:
        await self.client.close()
