
import json

import pytest

from agent.trace import Trace


def test_trace_saves_jsonl_file(tmp_path):
    trace = Trace(str(tmp_path))

    trace.add_step({
        "step": 1,
        "tokens": 100,
    })

    trace.add_tool_call({
        "name": "search_corpus",
        "status": "success",
        "retries": 0,
    })

    trace.add_tokens(100)

    path = trace.finish("final_answer")

    assert path.exists()
    assert path.suffix == ".jsonl"

    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["request_id"] == trace.request_id
    assert data["tokens_used"] == 100
    assert data["stop_reason"] == "final_answer"
    assert len(data["steps"]) == 1
    assert len(data["tool_calls"]) == 1
    assert data["total_cost"] == 0.0


def test_trace_rejects_negative_tokens(tmp_path):
    trace = Trace(str(tmp_path))

    with pytest.raises(ValueError):
        trace.add_tokens(-1)


def test_trace_cannot_be_saved_twice(tmp_path):
    trace = Trace(str(tmp_path))

    trace.finish("final_answer")

    with pytest.raises(RuntimeError):
        trace.finish("final_answer")


def test_trace_has_unique_request_ids(tmp_path):
    first = Trace(str(tmp_path))
    second = Trace(str(tmp_path))

    assert first.request_id != second.request_id


def test_trace_stores_unicode(tmp_path):
    trace = Trace(str(tmp_path))

    trace.add_step({
        "message": "Анализ кибербезопасности",
    })

    path = trace.finish("final_answer")

    content = path.read_text(encoding="utf-8")

    assert "Анализ кибербезопасности" in content
