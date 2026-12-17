
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class RAGConfig:
    project_path: Path
    qdrant_path: Path
    chunks_path: Path
    collection: str
    fusion: str
    rerank: bool
    top_k: int
    context_token_budget: int
    source_routing: bool

    @classmethod
    def from_env(cls) -> "RAGConfig":
        load_dotenv()

        project_path = Path(
            os.getenv(
                "RAG_PROJECT_PATH",
                r"D:\project-ai-2-course",
            )
        ).resolve()

        qdrant_path = Path(
            os.getenv(
                "RAG_QDRANT_PATH",
                str(project_path / "data/index/qdrant_active"),
            )
        ).resolve()

        chunks_path = Path(
            os.getenv(
                "RAG_CHUNKS_PATH",
                str(
                    project_path
                    / "data/processed/variants/section_v4.jsonl"
                ),
            )
        ).resolve()

        config = cls(
            project_path=project_path,
            qdrant_path=qdrant_path,
            chunks_path=chunks_path,
            collection=os.getenv(
                "RAG_COLLECTION",
                "cybersecurity_sections_v4",
            ),
            fusion=os.getenv("RAG_FUSION", "equal_rrf"),
            rerank=os.getenv("RAG_RERANK", "true").lower() == "true",
            top_k=int(os.getenv("RAG_TOP_K", "5")),
            context_token_budget=int(
                os.getenv("RAG_CONTEXT_TOKEN_BUDGET", "2500")
            ),
            source_routing=os.getenv(
                "RAG_SOURCE_ROUTING", "false"
            ).lower() == "true",
        )

        config.validate()
        return config

    def validate(self) -> None:
        if not self.project_path.is_dir():
            raise FileNotFoundError(
                f"RAG project not found: {self.project_path}"
            )

        if not self.qdrant_path.is_dir():
            raise FileNotFoundError(
                f"Qdrant directory not found: {self.qdrant_path}"
            )

        if not self.chunks_path.is_file():
            raise FileNotFoundError(
                f"Chunks file not found: {self.chunks_path}"
            )

        if not self.collection.strip():
            raise ValueError("RAG_COLLECTION cannot be empty.")

        if self.top_k < 1:
            raise ValueError("RAG_TOP_K must be at least 1.")

        if self.context_token_budget < 1:
            raise ValueError(
                "RAG_CONTEXT_TOKEN_BUDGET must be positive."
            )
