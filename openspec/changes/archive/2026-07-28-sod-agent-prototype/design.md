## Context

Greenfield under `prototipo/`. Stories in `user-stories.md`. Stack: Python >= 3.11, `uv`, Claude Agent SDK (`claude-agent-sdk`). No DB. Mock JSON only.

## Goals / Non-Goals

**Goals:**

- Pure agent: Claude chooses tool calls; no pre-scan pipeline.
- Detect treasury SOD conflicts; label technical vs real using activity (90 days).
- Light investigation via change log.
- Few short files; CLI and a minimal local UI.

**Non-Goals:**

- Weekly report (HU-003), exceptions (HU-004), remediación writes.
- Real IAM / ticketing APIs.
- Docker, multi-agent, auth on the UI.

## Decisions

1. **Claude Agent SDK over raw Messages API**  
   SDK owns the tool loop. Use `@tool`, `create_sdk_mcp_server`, `query`, `ClaudeAgentOptions`.  
   Alt: manual tool loop with `anthropic` — more code, same demos.

2. **Pure agent (no hybrid pre-filter)**  
   Pedagogical: show autonomous tool use.  
   Alt: Python scan then agent investigate — faster, less agentic.

3. **Tools = read + matrix check only**  
   Deterministic matrix evaluation in code. LLM interprets and reports.  
   Tools: `list_users`, `get_permissions`, `check_sod_matrix`, `get_activity`, `get_change_log`.

4. **Flat layout**  
   `main.py`, `agent.py`, `tools.py`, `ui.py`, `data/*.json`. No deep packages.

5. **Minimal UI (Gradio)**  
   One page: prompt + run button + markdown report. Localhost only.  
   Alt: FastAPI HTML — more files for the same demo.

6. **Auth**  
   `ANTHROPIC_API_KEY` via `.env` / `python-dotenv`. Never commit secrets.

## Risks / Trade-offs

- [Agent skips a tool] → Strict system prompt; small fixtures (5–8 users).
- [SDK / model cost latency] → Acceptable for demo; one prompt per run.
- [Non-deterministic wording] → Assert tool-backed facts in smoke notes; do not unit-test LLM prose.

## Migration Plan

N/A (new prototype). Rollback: delete package files.

## Open Questions

- None for v0.
