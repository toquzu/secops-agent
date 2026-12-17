
import os
from dataclasses import dataclass
from enum import StrEnum


class StopReason(StrEnum):
    FINAL_ANSWER = "final_answer"
    MAX_STEPS = "max_steps"
    TOKEN_BUDGET = "token_budget"
    REQUEST_TIMEOUT = "request_timeout"
    ERROR = "error"


@dataclass(frozen=True)
class AgentLimits:
    max_steps: int
    max_tokens_per_request: int
    tool_timeout_s: float
    request_timeout_s: float

    @classmethod
    def from_env(cls) -> "AgentLimits":
        return cls(
            max_steps=int(os.getenv("MAX_STEPS", "8")),
            max_tokens_per_request=int(
                os.getenv("MAX_TOKENS_PER_REQUEST", "4096")
            ),
            tool_timeout_s=float(os.getenv("TOOL_TIMEOUT_S", "30")),
            request_timeout_s=float(
                os.getenv("REQUEST_TIMEOUT_S", "180")
            ),
        )

    def validate(self) -> None:
        if self.max_steps < 1:
            raise ValueError("MAX_STEPS must be at least 1.")

        if self.max_tokens_per_request < 1:
            raise ValueError(
                "MAX_TOKENS_PER_REQUEST must be at least 1."
            )

        if self.tool_timeout_s <= 0:
            raise ValueError("TOOL_TIMEOUT_S must be positive.")

        if self.request_timeout_s <= 0:
            raise ValueError("REQUEST_TIMEOUT_S must be positive.")


@dataclass
class RequestBudget:
    limits: AgentLimits
    steps_used: int = 0
    tokens_used: int = 0

    def can_continue(self) -> bool:
        return (
            self.steps_used < self.limits.max_steps
            and self.tokens_used < self.limits.max_tokens_per_request
        )

    def add_step(self) -> None:
        self.steps_used += 1

    def add_tokens(self, count: int) -> None:
        if count < 0:
            raise ValueError("Token count cannot be negative.")

        self.tokens_used += count

    def stop_reason(self) -> StopReason | None:
        if self.steps_used >= self.limits.max_steps:
            return StopReason.MAX_STEPS

        if self.tokens_used >= self.limits.max_tokens_per_request:
            return StopReason.TOKEN_BUDGET

        return None
