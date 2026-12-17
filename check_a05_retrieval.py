
import os
import sys
from pathlib import Path

RAG_PROJECT = Path(r"D:\project-ai-2-course")

os.environ["QDRANT_PATH"] = str(
    RAG_PROJECT / "data" / "index" / "qdrant_active"
)

sys.path.insert(0, str(RAG_PROJECT))

from src.search.production import retrieve_evidence
from src.search.retrieval import HybridRetriever, load_chunks

QUERY = (
    "A05:2025 Injection "
    "Example attack scenarios "
    "SQL Injection HQL Injection "
    "OS Command Injection"
)


def main():
    chunks_path = (
        RAG_PROJECT / "data" / "processed" / "variants" / "section_v4.jsonl"
    )

    chunks = load_chunks(chunks_path)

    retriever = HybridRetriever(
        chunks=chunks,
        collection_name="cybersecurity_sections_v4",
    )

    try:
        evidence = retrieve_evidence(
            QUERY,
            retriever,
            method="hybrid",
            limit=5,
            rerank=True,
        )

        print("\nSEARCH QUERY:")
        print(evidence.search_query)

        print("\nRETRIEVED EVIDENCE:")
        print("=" * 70)

        for index, result in enumerate(evidence.results, 1):
            chunk = result.chunk

            print(f"\n[{index}] Score: {result.score:.4f}")
            print(f"Source ID: {chunk.get('doc_id')}")
            print(f"Title: {chunk.get('title')}")
            print(f"Section: {chunk.get('section')}")
            print("-" * 70)
            print(chunk.get("text", ""))

    finally:
        retriever.close()


if __name__ == "__main__":
    main()
