## Context

SOD prototype uses Claude Agent SDK `query()` with in-process MCP tools. `ResultMessage` already exposes cost and duration; `ToolUseBlock` exposes tool names. There is no automatic LangSmith wrapper for this SDK, so tracing must be manual.

## Goals / Non-Goals

**Goals:**

- One LangSmith parent run per `run_scan`.
- Child tool spans for each tool invocation.
- Attach cost (USD) and latency (ms) from `ResultMessage`.
- Works when LangSmith env is set; silent skip when not.
- Keep Spanish user-facing report; metrics footer may be Spanish labels.

**Non-Goals:**

- Migrating to LangChain agents.
- Online evals / datasets.
- Changing SOD business logic or fixtures.
- Completing `ripley-ui-theme`.

## Decisions

1. **Manual `@traceable` / RunTree over hoping for auto-instrumentation**  
   Agent SDK is not OpenAI-wrapped. Collect messages in `run_scan`, post spans from collected `ToolUseBlock` + `ResultMessage`.  
   Alt: OpenTelemetry exporter — heavier for a class demo.

2. **Thin `tracing.py` helper**  
   Isolate LangSmith imports so unit tests can run without API key.  
   Alt: all logic in `agent.py` — shorter but harder to stub.

3. **Env gate**  
   Trace only if `LANGSMITH_TRACING` is truthy and `LANGSMITH_API_KEY` is set.  
   Project name: `LANGSMITH_PROJECT` default `sod-agent-prototype`.

4. **Metrics footer (optional but useful in class)**  
   Append after the Spanish report: costo, latencia, tools. Does not replace LangSmith UI.

## Risks / Trade-offs

- [SDK message shape changes] → Pin `claude-agent-sdk`; guard isinstance checks.
- [PII in tool inputs to LangSmith] → Log tool name + short arg keys; avoid dumping full user PII if fixtures grow.
- [Network failure to LangSmith] → Catch and continue; never fail the SOD scan for tracing errors.
- [Double cost accounting] → Prefer `ResultMessage.total_cost_usd` once on parent run, not per fake LLM span.

## Migration Plan

Add dependency; document env in README / `.env.example`. Rollback: unset tracing env or remove helper calls.

## Open Questions

- None for v0 (footer on by default when metrics exist).
