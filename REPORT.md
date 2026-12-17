
# SecOps Agent - Technical Report

## 1. Project Overview

SecOps Agent is an independent local AI cybersecurity assistant built with Python and Ollama.

It uses a multi-step agent architecture to answer cybersecurity questions using retrieved evidence from an existing RAG knowledge base.

## 2. Development Environment

- OS: Windows
- Python: 3.13
- LLM runtime: Ollama
- LLM model: Qwen 2.5 3B Instruct
- API: OpenAI-compatible local API
- Vector database: Qdrant
- Validation: Pydantic
- Local database: SQLite
- Testing: pytest
- Code quality: Ruff

## 3. Architecture

The project contains:

- Agent Loop - controls multi-step execution.
- Local LLM Client - communicates with Ollama.
- Tool Registry - loads versioned YAML tool definitions.
- Tool Executor - validates and executes tools.
- Retry Manager - retries only safe, idempotent operations.
- Fault Injection - simulates service failures.
- Approval Manager - requests human approval.
- RAG Adapter - connects to the existing cybersecurity corpus.
- OWASP Retrieval - supports exact A01-A10 category filtering.
- Ticket Store - creates mock ServiceDesk tickets.
- Trace Manager - records execution details in JSONL.
- Evaluation Framework - runs deterministic scenarios.

## 4. RAG Integration

The agent connects to:

`D:\project-ai-2-course`

Selected Qdrant collection:

`cybersecurity_sections_v4`

Retrieval configuration:

- Hybrid search.
- Equal RRF fusion.
- Reranking.
- Configurable result limit.
- Exact filtering by OWASP document ID.

The original RAG project remains separate from the SecOps Agent repository.

## 5. Security Controls

Implemented controls:

- Pydantic validation of tool arguments and results.
- Explicit human approval for side-effect operations.
- Retry restrictions for safe operations.
- Execution timeouts.
- Step and token budgets.
- Fault injection for testing.
- Idempotency keys for ticket creation.
- Retrieved documents treated as untrusted data.
- Local execution traces.
- Secrets excluded from Git.

## 6. Tools

### search_corpus

Searches the cybersecurity knowledge base and returns source IDs, titles, relevance scores and snippets.

### create_ticket

Creates a mock ServiceDesk ticket in SQLite.

Required fields:

- Title.
- Severity.
- Asset.
- Description.

Human approval is required before execution.

## 7. Evaluation Results

The deterministic evaluation suite completed successfully.

| Scenario | Result |
|---|---|
| Normal corpus search | PASS |
| OWASP search | PASS |
| No tool needed | PASS |
| No corpus answer | PASS |
| Token budget | PASS |
| Service 503 | PASS |
| Schema corruption | PASS |
| Approval denied | PASS |

Total: 8/8 scenarios passed.

## 8. Automated Testing

The project test suite completed with:

- 38 tests passed.
- No test failures.
- Ruff reported no code quality issues.

## 9. Limitations

- Local LLM responses can contain unsupported information.
- Retrieval quality depends on corpus content and ranking.
- Ticket creation uses a local SQLite mock.
- MCP integration is not a complete production server.
- Security-critical results require human verification.

## 10. Conclusion

The project demonstrates a local AI cybersecurity agent with RAG integration, controlled tool execution, validation, human approval, reliability testing and deterministic evaluation.

The implementation provides a foundation for further development into a more advanced cybersecurity operations assistant.
