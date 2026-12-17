
import asyncio
import os
import random
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


RETRYABLE_ERRORS = {"timeout", "429", "503"}


def retry_allowed(*, idempotent: bool, side_effect: bool) -> bool:
    return idempotent and not side_effect


def retry_settings() -> tuple[int, float, float]:
    max_retries = int(os.getenv("MAX_RETRIES", "3"))
    base_delay = float(os.getenv("RETRY_BASE_DELAY_S", "1.0"))
    max_delay = float(os.getenv("RETRY_MAX_DELAY_S", "8.0"))

    if max_retries < 0:
        raise ValueError("MAX_RETRIES cannot be negative.")

    if base_delay < 0 or max_delay < 0:
        raise ValueError("Retry delays cannot be negative.")

    return max_retries, base_delay, max_delay


async def run_with_retry(
    operation: Callable[[], Awaitable[T]],
    *,
    idempotent: bool,
    side_effect: bool,
) -> tuple[T, int]:
    """Run an async operation with safe exponential-backoff retries."""

    if not retry_allowed(
        idempotent=idempotent,
        side_effect=side_effect,
    ):
        return await operation(), 0

    max_retries, base_delay, max_delay = retry_settings()
    retries = 0

    while True:
        try:
            return await operation(), retries

        except asyncio.TimeoutError:
            error_type = "timeout"

        except Exception as exc:
            error_type = getattr(exc, "fault_type", None)

            if error_type not in RETRYABLE_ERRORS:
                raise

        if retries >= max_retries:
            raise RuntimeError(
                f"Service unavailable after {retries + 1} attempts."
            )

        delay = min(base_delay * (2 ** retries), max_delay)
        delay *= random.uniform(0.8, 1.2)

        await asyncio.sleep(delay)
        retries += 1
