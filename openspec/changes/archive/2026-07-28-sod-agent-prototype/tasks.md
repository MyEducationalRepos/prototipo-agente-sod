## 1. Setup

- [x] 1.1 Add `pyproject.toml` with `claude-agent-sdk`, `python-dotenv`; Python >= 3.11
- [x] 1.2 Add `.env.example` (`ANTHROPIC_API_KEY`), `.gitignore`, short `README.md`

## 2. Fixtures

- [x] 2.1 Add `data/users.json` and `data/permissions.json` (incl. Juan, María, one clean)
- [x] 2.2 Add `data/sod_matrix.json` (3 conflict pairs from HU-001)
- [x] 2.3 Add `data/activity.json` and `data/change_log.json` (technical vs real + origin)

## 3. Agent

- [x] 3.1 Implement `tools.py`: five `@tool`s + `create_sdk_mcp_server("sod", ...)`
- [x] 3.2 Implement `agent.py`: short system prompt + `ClaudeAgentOptions` (allowed MCP tools)
- [x] 3.3 Implement `main.py`: load dotenv, `query(...)`, print assistant text
- [x] 3.4 Implement `ui.py`: Gradio (prompt + run + markdown report)

## 4. Smoke

- [x] 4.1 `uv sync` and run once; confirm agent reports CRITICAL conflicts and technical/real labels
