
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SearchCorpusArgs(StrictModel):
    query: str = Field(min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)
    doc_type: str | None = None


class SearchResultItem(StrictModel):
    source_id: str
    title: str
    date: str | None = None
    score: float
    snippets: list[str] = Field(default_factory=list)


class SearchCorpusResult(StrictModel):
    results: list[SearchResultItem]
    total: int = Field(ge=0)


class CreateTicketArgs(StrictModel):
    title: str = Field(min_length=3, max_length=200)
    severity: Literal["low", "medium", "high", "critical"]
    asset: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=10, max_length=5000)


class CreateTicketResult(StrictModel):
    ticket_id: str
    status: str
    created: bool
