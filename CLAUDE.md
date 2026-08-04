# CLAUDE.md — sod-agent-prototype

## Status

| Item | State |
|------|--------|
| OpenSpec change `sod-agent-prototype` | Archived → `openspec/changes/archive/2026-07-28-sod-agent-prototype/` |
| LangSmith | Archived → `openspec/changes/archive/2026-08-03-langsmith-observability/` |
| Main specs | `sod-scan`, `sod-investigate`, `langsmith-trace`, `ripley-ui-brand` |
| Deterministic fixture tests | Pass (`uv run pytest`) |
| Gradio UI | Ripley theme on `127.0.0.1:7860` (logo + purple/red/gold) |
| Last audit | 03-08-26 22:30 — pytest 9/9; UI 200; ruff clean; uncommitted WIP |
| Docker / DB | Out of scope |

## Stack

Python 3.12 (arm64 Homebrew) + `uv` + Claude Agent SDK + Gradio + JSON fixtures.

## Run

```bash
uv sync --python /opt/homebrew/bin/python3.12
cp .env.example .env   # set ANTHROPIC_API_KEY
uv run pytest -q
uv run python main.py
uv run python ui.py
```
