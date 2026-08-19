## Context

Prototype SOD auditor: Claude Agent SDK, one `run_scan`, five MCP tools over JSON fixtures. Matrix check (`conflicts_for`) is already deterministic. Classification tecnico/real, origen, and report fields are prompt-only free text. LangSmith child spans are stubs. Design non-goals from the archived prototype still hold: no multi-agent, no Docker/DB.

Classroom constraint: keep a visible agent tool loop; harden facts and reporting without replacing the agent with a pure Python pipeline.

## Goals / Non-Goals

**Goals:**

- Deterministic classification and fact assembly (Assembled Reformat / P30).
- Structured report schema + post-validation + one Reflection retry (Grammar / Guardrails / Reflection).
- Phase allowlists and scan tool ordering (Action-Selector / Plan-Then-Execute).
- Richer tool payloads and minimized change-log context.
- Testable orchestration via Dependency Injection; golden fact fixtures.
- LangSmith spans with tool args/results; guardrail activation log.

**Non-Goals:**

- Multi-agent, RAG, online LLM-as-Judge in the hot path (offline judge rubric doc/tests only).
- Replacing the agent loop with Template Generation for the full scan.
- HU-003 weekly report, HU-004 exceptions, real IAM APIs.

## Decisions

1. **Hybrid fact path, not hybrid pre-scan of all users**  
   Keep the agent discovering users/permissions/conflicts via tools. After tools return, Python may also expose `assemble_facts(user_id)` / `classify_conflict` as tools so the model reads trusted labels. Final step: pass assembled facts JSON into a reformat-only prompt (or a second `query` call with no tools).  
   Alt: full pre-scan in Python then agent only investigates — rejected; breaks pedagogy of autonomous tool use.

2. **`classify_conflict` in `tools.py`**  
   Rule: for pair `(perm_a, perm_b)`, count activity rows with `count_90d > 0` on each side. Both sides used → `real`; else → `tecnico`. Same rule currently in SYSTEM text.  
   Alt: leave classification to LLM — rejected; audit risk.

3. **Assembled Reformat as a post-pass**  
   After the agent tool loop, build `facts: list[ConflictFact]` from tool results recorded during the run (or re-call helpers for users that hit `check_sod_matrix` with non-empty conflicts). LLM receives only facts + reformat prompt; `allowed_tools=[]`. Output MUST match a Pydantic `SodReport` schema (or JSON schema validated in Python).  
   Alt: single-turn agent emits JSON via prompt begging — rejected (Grammar antipattern).

4. **Guardrails + one Reflection**  
   Validator checks: every reported conflict exists in facts; `tipo` matches; origen fields subset of change-log events; no English markers in narrative fields. On failure: one regenerate with critique appended. Log each activation to `guards.log` (or `logs/guards.log`).  
   Alt: infinite retry — rejected (latency).

5. **Phases without multi-agent**  
   `run_scan(phase="scan"|"investigate")` or separate entrypoints sharing helpers. Scan allowlist: list/permissions/matrix/classify. Investigate adds activity/change_log (minimized). Separate SYSTEM strings. Default CLI/UI path runs scan then investigate for conflicted users, or one combined phase for demos — prefer **combined demo path** that still applies order checks: before activity/change_log, matrix must have been called.  
   Simpler v1: keep one `run_scan` but enforce order in a thin wrapper that filters/rejects out-of-order tool use if the SDK supports hooks; if not, document order in prompt AND post-check that required tools ran before accepting the report.  
   **Chosen v1:** post-check tool sequence + phase-specific prompts selectable via `phase` arg; allowlists differ by phase. Combined default = investigate allowlist (superset) with scan-first prompt ordering, plus sequence post-check.

6. **Context minimization for change_log**  
   New helper/tool `get_change_log_for_perms(user_id, permissions_csv)` returns only events whose permission is in the conflict set (or grants that introduced those perms). Keep `get_change_log` for investigate demos or deprecate in allowlist in favor of minimized tool.

7. **Dependency Injection**  
   `run_scan(..., query_fn=query)` defaulting to SDK `query`. Tests inject an async generator of canned messages / or skip LLM and test `assemble_facts` + `validate_report` + `format_report` directly.

8. **Tracing**  
   Record `ToolUseBlock` name + input; when tool results appear in the message stream, attach result summary to the matching child span (or store pairs during the loop). If SDK only yields ToolUseBlock without results in the same message, record use inputs at minimum and result text length/hash when available from subsequent User/tool result messages if exposed. Minimum bar: inputs on child spans (upgrade from stub).

9. **Offline LLM-as-Judge**  
   Ship a rubric markdown under `openspec/...` or `evals/rubric-sod-report.md` and optional skipped test marked for manual/CI-with-key runs. Not required in default `pytest -q`.

## Risks / Trade-offs

- [Agent still skips tools] → Sequence post-check fails the run or triggers reflection with "faltan herramientas".
- [Reformat invents users] → Validator drops/fails any conflict not in facts; Reflection once.
- [Two LLM calls (explore + reformat) increase cost] → Acceptable for reliability demo; document in metrics footer.
- [SDK lacks tool-result hooks for tracing] → Trace inputs always; results best-effort.
- [Order enforcement too strict for pedagogy] → Fail soft: warn in footer + guard log, still attempt reformat from whatever facts exist.

## Migration Plan

1. Land helpers + tests (no behavior change to CLI if feature-flagged — prefer direct cutover; prototype has no users in prod).
2. Cut over `run_scan` to assemble + reformat + validate.
3. Rollback: revert `agent.py` / `tools.py` to prior commit.

## Open Questions

- None for v0; combined investigate-superset allowlist with sequence post-check is the default.
