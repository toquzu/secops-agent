
"""OWASP Top 10:2025 category retrieval."""

import re

from rag.adapter import RAGAdapter
from tools.schemas import SearchCorpusResult


def detect_owasp_category(query: str) -> str | None:
    match = re.search(r"\ba\s*0?(10|[1-9])\b", query, re.IGNORECASE)

    if not match:
        return None

    number = int(match.group(1))
    return f"owasp_top10_2025_a{number:02d}"


def search_owasp(adapter: RAGAdapter, query: str, top_k: int = 5):
    doc_id = detect_owasp_category(query)

    if doc_id is None:
        return adapter.search(query, top_k=top_k)

    main_results = adapter.search(
        query=query,
        top_k=top_k,
        doc_id=doc_id,
    )

    scenario_results = adapter.search(
        query=(
            f"{query} Example attack scenarios "
            "SQL Injection HQL Injection OS Command Injection"
        ),
        top_k=3,
        doc_id=doc_id,
    )

    if not isinstance(main_results, SearchCorpusResult) or not isinstance(
        scenario_results, SearchCorpusResult
    ):
        return main_results

    combined = []
    seen = set()

    for item in [*scenario_results.results, *main_results.results]:
        key = (item.source_id, tuple(item.snippets))

        if key not in seen:
            seen.add(key)
            combined.append(item)

    return main_results.model_copy(
        update={
            "results": combined[:top_k],
            "total": len(combined[:top_k]),
        }
    )
