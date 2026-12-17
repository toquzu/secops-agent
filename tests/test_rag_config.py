
import pytest

from rag.config import RAGConfig


def test_config_loads_correct_paths(tmp_path):
    project = tmp_path / "old_rag_project"
    qdrant = project / "data" / "qdrant"
    chunks = project / "data" / "chunks.jsonl"

    qdrant.mkdir(parents=True)
    chunks.parent.mkdir(parents=True, exist_ok=True)
    chunks.write_text("{}", encoding="utf-8")

    config = RAGConfig(
        project_path=project,
        qdrant_path=qdrant,
        chunks_path=chunks,
        collection="cybersecurity_sections_v4",
        fusion="equal_rrf",
        rerank=True,
        top_k=5,
        context_token_budget=2500,
        source_routing=False,
    )

    config.validate()

    assert config.collection == "cybersecurity_sections_v4"
    assert config.rerank is True


def test_config_rejects_missing_project(tmp_path):
    config = RAGConfig(
        project_path=tmp_path / "missing",
        qdrant_path=tmp_path / "qdrant",
        chunks_path=tmp_path / "chunks.jsonl",
        collection="test",
        fusion="equal_rrf",
        rerank=True,
        top_k=5,
        context_token_budget=2500,
        source_routing=False,
    )

    with pytest.raises(FileNotFoundError):
        config.validate()


def test_config_rejects_empty_collection(tmp_path):
    project = tmp_path / "project"
    qdrant = project / "qdrant"
    chunks = project / "chunks.jsonl"

    qdrant.mkdir(parents=True)
    chunks.write_text("{}", encoding="utf-8")

    config = RAGConfig(
        project_path=project,
        qdrant_path=qdrant,
        chunks_path=chunks,
        collection=" ",
        fusion="equal_rrf",
        rerank=True,
        top_k=5,
        context_token_budget=2500,
        source_routing=False,
    )

    with pytest.raises(ValueError, match="RAG_COLLECTION"):
        config.validate()


def test_config_rejects_invalid_top_k(tmp_path):
    project = tmp_path / "project"
    qdrant = project / "qdrant"
    chunks = project / "chunks.jsonl"

    qdrant.mkdir(parents=True)
    chunks.write_text("{}", encoding="utf-8")

    config = RAGConfig(
        project_path=project,
        qdrant_path=qdrant,
        chunks_path=chunks,
        collection="test",
        fusion="equal_rrf",
        rerank=True,
        top_k=0,
        context_token_budget=2500,
        source_routing=False,
    )

    with pytest.raises(ValueError, match="RAG_TOP_K"):
        config.validate()
