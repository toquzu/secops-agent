
"""Read-only adapter for the existing cybersecurity RAG project."""
from __future__ import annotations

import sys
from typing import Any

from rag.config import RAGConfig
from tools.schemas import SearchCorpusResult, SearchResultItem


class RAGAdapter:
    """Connects the agent to the existing RAG without rebuilding its index."""

    def __init__(self, config: RAGConfig | None = None):
        self.config = config or RAGConfig.from_env()
        self.retriever = None
        self.store = None
        self._retrieve_evidence = None

    def _initialize(self) -> None:
        if self.retriever is not None:
            return

        project_path = str(self.config.project_path)
        if project_path not in sys.path:
            sys.path.insert(0, project_path)

        # The old QdrantStore reads this environment variable.
        import os
        os.environ["QDRANT_PATH"] = str(self.config.qdrant_path)

        from src.indexing.embedding_model import EmbeddingModel
        from src.indexing.qdrant_store import QdrantStore
        from src.search.production import retrieve_evidence
        from src.search.retrieval import HybridRetriever, load_chunks

        chunks = load_chunks(self.config.chunks_path)
        embedding_model = EmbeddingModel()

        self.store = QdrantStore(
            storage_path=str(self.config.qdrant_path),
            collection_name=self.config.collection,
            vector_size=embedding_model.dimension,
            create_if_missing=False,
        )

        self.retriever = HybridRetriever(
            chunks=chunks,
            embedding_model=embedding_model,
            store=self.store,
            collection_name=self.config.collection,
        )
        self._retrieve_evidence = retrieve_evidence

    @staticmethod
    def _get_value(data: dict, *keys: str, default: Any = "") -> Any:
        for key in keys:
            value = data.get(key)
            if value is not None and value != "":
                return value
        return default

    
    def search(
        self,
        query: str,
        top_k: int = 5,
        doc_type: str | None = None,
        doc_id: str | None = None,
    ) -> SearchCorpusResult:
        self._initialize()

        filters = {}
        if doc_type:
            filters["doc_type"] = doc_type
        if doc_id:
            filters["doc_id"] = doc_id

        evidence = self._retrieve_evidence(
            query,
            self.retriever,
            method="hybrid",
            limit=min(top_k, self.config.top_k),
            rerank=self.config.rerank,
            fusion=self.config.fusion,
            filters=filters,
            route=self.config.source_routing,
        )

        items = []
        seen = set()

        for result in evidence.results:
            chunk = result.chunk
            text = str(chunk.get("text", "")).strip()

            if not text:
                continue

            key = (
                str(chunk.get("doc_id", "")),
                " ".join(text.lower().split()),
            )
            if key in seen:
                continue
            seen.add(key)

            items.append(
                SearchResultItem(
                    source_id=str(
                        self._get_value(
                            chunk, "doc_id", "source", "source_url",
                            default="unknown",
                        )
                    ),
                    title=str(
                        self._get_value(
                            chunk, "title", "section",
                            default="Untitled source",
                        )
                    ),
                    date=str(
                        self._get_value(
                            chunk, "version_or_date", "version", "date",
                            default="",
                        )
                    ) or None,
                    score=float(result.score),
                    snippets=[text[:5000]],
                )
            )

        return SearchCorpusResult(results=items, total=len(items))


        items = []
        for result in evidence.results:
            chunk = result.chunk
            text = str(chunk.get("text", "")).strip()

            items.append(
                SearchResultItem(
                    source_id=str(
                        self._get_value(
                            chunk,
                            "doc_id",
                            "source",
                            "source_url",
                            default="unknown",
                        )
                    ),
                    title=str(
                        self._get_value(
                            chunk,
                            "title",
                            "section",
                            default="Untitled source",
                        )
                    ),
                    date=str(
                        self._get_value(
                            chunk,
                            "version_or_date",
                            "version",
                            "date",
                            default="",
                        )
                    ) or None,
                    score=float(result.score),
                    snippets=[text[:1600]] if text else [],
                )
            )

        return SearchCorpusResult(
            results=items,
            total=len(items),
        )

    def close(self) -> None:
        if self.retriever is not None:
            self.retriever = None

        if self.store is not None:
            self.store.close()
            self.store = None
