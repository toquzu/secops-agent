
from pathlib import Path
from types import SimpleNamespace

from rag.adapter import RAGAdapter
from rag.config import RAGConfig


def make_config():
    return RAGConfig(
        project_path=Path("."),
        qdrant_path=Path("."),
        chunks_path=Path("chunks.jsonl"),
        collection="cybersecurity_sections_v4",
        fusion="equal_rrf",
        rerank=True,
        top_k=5,
        context_token_budget=2500,
        source_routing=False,
    )


def test_adapter_converts_search_results():
    adapter = RAGAdapter(make_config())
    adapter._initialize = lambda: None
    adapter.retriever = "fake_retriever"

    def fake_retrieve(query, retriever, **kwargs):
        assert query == "SQL Injection"
        assert retriever == "fake_retriever"
        assert kwargs["limit"] == 5
        assert kwargs["rerank"] is True

        chunk = {
            "doc_id": "owasp_a05",
            "title": "A05:2025 Injection",
            "text": "SQL Injection is an injection vulnerability.",
            "version_or_date": "2025",
        }

        return SimpleNamespace(
            results=[
                SimpleNamespace(
                    chunk=chunk,
                    score=0.91,
                )
            ]
        )

    adapter._retrieve_evidence = fake_retrieve

    result = adapter.search("SQL Injection")

    assert result.total == 1
    assert result.results[0].source_id == "owasp_a05"
    assert result.results[0].title == "A05:2025 Injection"
    assert result.results[0].score == 0.91
    assert "SQL Injection" in result.results[0].snippets[0]


def test_adapter_passes_document_type_filter():
    adapter = RAGAdapter(make_config())
    adapter._initialize = lambda: None
    adapter.retriever = "fake_retriever"

    def fake_retrieve(query, retriever, **kwargs):
        assert kwargs["filters"] == {"doc_type": "OWASP"}
        return SimpleNamespace(results=[])

    adapter._retrieve_evidence = fake_retrieve

    result = adapter.search(
        "SQL Injection",
        doc_type="OWASP",
    )

    assert result.total == 0
    assert result.results == []


def test_adapter_limits_result_count():
    adapter = RAGAdapter(make_config())
    adapter._initialize = lambda: None
    adapter.retriever = "fake_retriever"

    def fake_retrieve(query, retriever, **kwargs):
        assert kwargs["limit"] == 2
        return SimpleNamespace(results=[])

    adapter._retrieve_evidence = fake_retrieve

    adapter.search("SQL Injection", top_k=2)
