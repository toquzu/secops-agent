
# Project Reflection - SecOps Agent

## 1. What I Built

I developed an independent local AI cybersecurity agent using Python and Ollama.

The agent uses a multi-step execution loop, retrieves cybersecurity evidence through an existing RAG system and executes controlled tools.

## 2. What I Learned

During development, I learned how to:

- Build an agent loop with tool calling.
- Integrate a local language model through an API.
- Connect an agent to a hybrid RAG system.
- Validate tool arguments using Pydantic.
- Define tools using versioned YAML files.
- Implement retries, timeouts and execution budgets.
- Require human approval for side-effect operations.
- Store tickets in SQLite.
- Record agent execution traces.
- Create automated tests and evaluation scenarios.

## 3. Main Challenges

The main challenges were:

- Connecting two independent Python projects.
- Integrating the existing Qdrant collection without rebuilding it.
- Implementing reliable tool execution.
- Handling model token limits.
- Improving retrieval for individual OWASP categories.
- Reducing unsupported information in LLM responses.

## 4. Security and Reliability

The project uses argument validation, approval checks, restricted retries, timeouts and fault injection.

These mechanisms demonstrate how an AI agent can operate with controlled permissions instead of unrestricted tool access.

## 5. Evaluation

The final verification included:

- 38 automated tests passed.
- 8 of 8 deterministic evaluation scenarios passed.
- Ruff code quality checks passed.
- Local Ollama integration tested successfully.

## 6. Limitations and Future Improvements

Future improvements could include:

- A complete MCP server.
- Better evidence-grounded answer generation.
- More retrieval evaluation datasets.
- Integration with a real ServiceDesk platform.
- More advanced agent memory.
- Improved monitoring and reporting.

## 7. Conclusion

This project helped me understand the practical development of local AI agents, RAG systems, tool execution and security controls.

It provides a working foundation for a local cybersecurity intelligence assistant.
