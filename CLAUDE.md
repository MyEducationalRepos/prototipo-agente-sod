# CLAUDE.md — sod-agent-prototype

## Status

| Item | State |
|------|--------|
| OpenSpec change `sod-agent-prototype` | Archived → `openspec/changes/archive/2026-07-28-sod-agent-prototype/` |
| Main specs | `sod-scan`, `sod-investigate` synced |
| Deterministic fixture tests | Pass (`uv run pytest`) |
| Gradio UI | Local `127.0.0.1:7860` (restart before class if curl fails) |
| Last audit | 28-07-26 19:55 — pytest 6/6; tree clean; UI down (ops) |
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
