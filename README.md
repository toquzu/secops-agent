
# SecOps Agent

A local AI-powered cybersecurity analyst built with Python and Ollama.

## Project Overview

SecOps Agent is an independent AI agent that answers cybersecurity questions using a local language model and an external read-only RAG knowledge base.

The agent uses controlled tools, structured validation, execution limits and human approval for operations that modify data.

## Main Features

- Local LLM integration through Ollama.
- Multi-step agent loop with tool calling.
- Hybrid cybersecurity document retrieval.
- OWASP Top 10:2025 category-specific search (A01-A10).
- Versioned YAML tool definitions.
- Pydantic argument and result validation.
- Execution budgets and timeouts.
- Controlled retries for safe operations.
- Fault injection for reliability testing.
- Human approval before ticket creation.
- Idempotent SQLite ServiceDesk tickets.
- JSONL execution traces.
- Deterministic evaluation framework.

## Architecture

- `agent/` - agent loop, LLM client, approvals, retries, execution and tracing.
- `tools/` - schemas and ticket storage.
- `rag/` - adapter and OWASP category retrieval.
- `prompts/` - system prompt and versioned tool definitions.
- `evals/` - deterministic evaluation scenarios and results.
- `tests/` - automated tests.
- `mcp_server/` - MCP integration extension point.

## Technology Stack

- Python 3.13
- Ollama
- Qwen 2.5 3B Instruct
- OpenAI-compatible API
- Pydantic
- Qdrant
- Hybrid retrieval and reranking
- SQLite
- pytest
- Ruff

## RAG Integration

The agent connects to the existing cybersecurity RAG project:

`D:\project-ai-2-course`

Selected collection:

`cybersecurity_sections_v4`

Retrieval configuration:
- Hybrid search
- Equal RRF fusion
- Reranking
- Configurable top-k
- Exact OWASP document filtering

The original RAG project is kept separate and is not modified by the agent.

## Safety

- Tool arguments are validated before execution.
- Side-effect operations require explicit human approval.
- Retries are restricted to idempotent tools without side effects.
- Tool execution has timeouts.
- Retrieved documents are treated as untrusted data.
- SQLite ticket creation uses idempotency keys.
- Secrets are excluded from version control.

## Configuration

Copy `.env.example` to `.env` and configure the local Ollama and RAG paths.

Never commit `.env` or other secrets.

## Running

```bash
python main.py
```

## Testing

```bash
python -m pytest
```

## Evaluation

```bash
python evals/run_eval.py
```

## Code Quality

```bash
python -m ruff check .
```

## Current Verification

- Automated tests: 38 passed.
- Evaluation scenarios: 8/8 passed.
- Ruff: all checks passed.
- Local Ollama integration: verified.
- OWASP A05 retrieval: verified.

## Limitations

- Local model responses may contain unsupported details.
- Retrieval quality depends on the source corpus.
- ServiceDesk integration is a local SQLite mock, not a production ticketing platform.
- MCP server integration is an extension point.
- Human review is required for security-critical conclusions and actions.
