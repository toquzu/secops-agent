

import pytest

from agent.retry import retry_allowed, run_with_retry


class TemporaryError(Exception):
    fault_type = "503"


@pytest.mark.asyncio
async def test_safe_operation_retries_after_503(monkeypatch):
    monkeypatch.setenv("MAX_RETRIES", "2")
    monkeypatch.setattr("agent.retry.asyncio.sleep", no_sleep)

    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise TemporaryError("Service unavailable")

        return "success"

    result, retries = await run_with_retry(
        operation,
        idempotent=True,
        side_effect=False,
    )

    assert result == "success"
    assert retries == 2
    assert attempts == 3


@pytest.mark.asyncio
async def test_side_effect_operation_is_not_retried():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1
        raise TemporaryError("Service unavailable")

    with pytest.raises(TemporaryError):
        await run_with_retry(
            operation,
            idempotent=True,
            side_effect=True,
        )

    assert attempts == 1


@pytest.mark.asyncio
async def test_retry_stops_after_max_retries(monkeypatch):
    monkeypatch.setenv("MAX_RETRIES", "2")
    monkeypatch.setattr("agent.retry.asyncio.sleep", no_sleep)

    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1
        raise TemporaryError("Service unavailable")

    with pytest.raises(RuntimeError, match="Service unavailable"):
        await run_with_retry(
            operation,
            idempotent=True,
            side_effect=False,
        )

    assert attempts == 3


def test_retry_allowed_only_for_safe_operations():
    assert retry_allowed(idempotent=True, side_effect=False)
    assert not retry_allowed(idempotent=True, side_effect=True)
    assert not retry_allowed(idempotent=False, side_effect=False)


async def no_sleep(delay):
    pass
