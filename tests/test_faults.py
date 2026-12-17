
import pytest

from agent.faults import (
    FaultConfig,
    InjectedFault,
    corrupt_schema,
    inject_fault,
)


def test_timeout_fault_is_injected():
    config = FaultConfig(
        faults={"timeout"},
        tools={"search_corpus"},
    )

    with pytest.raises(InjectedFault) as error:
        inject_fault(config, "search_corpus")

    assert error.value.fault_type == "timeout"


def test_503_fault_is_injected():
    config = FaultConfig(
        faults={"503"},
        tools={"search_corpus"},
    )

    with pytest.raises(InjectedFault) as error:
        inject_fault(config, "search_corpus")

    assert error.value.fault_type == "503"


def test_429_fault_is_injected():
    config = FaultConfig(
        faults={"429"},
        tools={"search_corpus"},
    )

    with pytest.raises(InjectedFault) as error:
        inject_fault(config, "search_corpus")

    assert error.value.fault_type == "429"


def test_fault_only_affects_selected_tool():
    config = FaultConfig(
        faults={"503"},
        tools={"search_corpus"},
    )

    inject_fault(config, "create_ticket")


def test_schema_fault_removes_required_field():
    config = FaultConfig(
        faults={"schema"},
        tools={"search_corpus"},
    )

    original = {
        "results": [],
        "total": 0,
    }

    corrupted = corrupt_schema(
        config,
        "search_corpus",
        original,
    )

    assert len(corrupted) == 1
    assert len(original) == 2


def test_schema_fault_does_not_affect_other_tools():
    config = FaultConfig(
        faults={"schema"},
        tools={"search_corpus"},
    )

    result = {"ticket_id": "SEC-123"}

    unchanged = corrupt_schema(
        config,
        "create_ticket",
        result,
    )

    assert unchanged == result


def test_unknown_fault_is_rejected(monkeypatch):
    monkeypatch.setenv("FAULTS", "unknown")
    monkeypatch.setenv("FAULT_TOOLS", "")

    with pytest.raises(ValueError, match="Unknown fault"):
        FaultConfig.from_env()
