## Why

The SOD agent leaves conflict classification (tecnico vs real), origin citation, and report fields to free-text LLM prose. That risks invented or mislabeled audit facts. Design-pattern review (Assembled Reformat, Grammar, Guardrails, Tool Calling defenses, Reflection, Dependency Injection) shows concrete gaps to close while keeping the single pure-agent pedagogy.

## What Changes

- Add deterministic `classify_conflict` and fact-assembly helpers/tools so tecnico/real and origen come from fixtures, not model invention.
- Switch the final report path to Assembled Reformat: LLM reformats a trusted facts payload into Spanish; structured schema for the report.
- Post-validate the report against assembled facts; one Reflection retry on failure; log guardrail activations.
- Harden tool use: phase allowlists (scan vs investigate), plan-then-execute ordering for core scan tools, context-minimized change-log returns.
- Enrich LangSmith tool spans with args/results (not stub `status: called`).
- Add Dependency Injection for `query` so orchestration and fact golden fixtures are unit-testable without a live LLM.
- Separate system prompts for scan vs investigate (same agent, no multi-agent).
- Out of scope: multi-agent, RAG, Template Generation replacing the agent loop, HU-003/HU-004, Docker/DB.

## Capabilities

### New Capabilities

- `sod-facts-reformat`: Deterministic fact assembly + structured Spanish reformat of the audit report.
- `sod-report-guardrails`: Validate report against facts; one reflection retry; guardrail activation log.

### Modified Capabilities

- `sod-scan`: Classification tecnico/real MUST be tool-backed (deterministic), not prompt-only.
- `sod-investigate`: Origin facts MUST come from minimized change-log data; investigate phase uses its own prompt/allowlist.
- `langsmith-trace`: Tool child spans MUST include args and result summaries.

## Impact

- Code: `tools.py`, `agent.py`, `tracing.py`; new small modules if needed (`facts.py`, `guardrails.py`); `tests/`.
- Deps: possibly `pydantic` if not already present (structured report schema).
- Specs: deltas on `sod-scan`, `sod-investigate`, `langsmith-trace`; new `sod-facts-reformat`, `sod-report-guardrails`.
- Non-goals preserved: single agent, no Docker/DB, no multi-agent.
