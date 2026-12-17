
"""Runtime handlers for the agent tools."""

from __future__ import annotations

import asyncio
from typing import Any

from rag.adapter import RAGAdapter
from rag.owasp import search_owasp
from tools.ticket_store import TicketStore

_rag_adapter: RAGAdapter | None = None
_ticket_store: TicketStore | None = None


def get_rag_adapter() -> RAGAdapter:
    global _rag_adapter

    if _rag_adapter is None:
        _rag_adapter = RAGAdapter()

    return _rag_adapter


def get_ticket_store() -> TicketStore:
    global _ticket_store

    if _ticket_store is None:
        _ticket_store = TicketStore()

    return _ticket_store


async def search_corpus(query, top_k=5, doc_type=None):
    adapter = get_rag_adapter()

    result = await asyncio.to_thread(
        search_owasp,
        adapter,
        query,
        top_k,
    )

    return result.model_dump()


async def create_ticket(
    title: str,
    severity: str,
    asset: str,
    description: str,
) -> dict[str, Any]:
    """Create a mock ServiceDesk ticket in SQLite."""

    return await asyncio.to_thread(
        get_ticket_store().create_ticket,
        title,
        severity,
        asset,
        description,
    )


def close_handlers() -> None:
    """Close resources used by tool handlers."""

    global _rag_adapter, _ticket_store

    if _rag_adapter is not None:
        _rag_adapter.close()
        _rag_adapter = None

    _ticket_store = None
