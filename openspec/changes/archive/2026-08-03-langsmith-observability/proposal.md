## Why

Classroom demos need visible cost, latency, and tool usage after each SOD run. Today the Agent SDK loop discards that telemetry; LangSmith gives a shared trace UI for the teacher and students.

## What Changes

- Add LangSmith tracing around `run_scan` (parent run + child spans per tool call).
- Record from `ResultMessage`: `total_cost_usd`, `duration_ms` / `duration_api_ms`, `num_turns`.
- Record each `ToolUseBlock` name (and inputs summary) as a tool span.
- Enable via env (`LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`); no-op when unset.
- Optionally show a short Spanish metrics footer in CLI/UI (cost, latency, tools used).
- Out of scope: full LangChain rewrite, eval datasets, Ripley UI theme (`ripley-ui-theme` remains separate).

## Capabilities

### New Capabilities

- `langsmith-trace`: Each SOD scan emits a LangSmith trace with cost, latency, and tools used.

### Modified Capabilities

- (none)

## Impact

- Code: `agent.py` (and small helper, e.g. `tracing.py`); maybe `ui.py` / `main.py` for metrics footer.
- Deps: `langsmith`.
- Config: `.env.example` keys for LangSmith (never commit secrets).
