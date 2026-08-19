## 1. Facts and tools

- [ ] 1.1 Add `classify_conflict` helper + MCP tool (tecnico/real from activity)
- [ ] 1.2 Add `change_log_for_perms` helper + minimized MCP tool
- [ ] 1.3 Add `assemble_treasury_facts` (or per-user) structured facts builder
- [ ] 1.4 Enrich tool return payloads with named fields (keep JSON text content)

## 2. Guardrails and report

- [ ] 2.1 Add report schema + deterministic Spanish renderer from facts
- [ ] 2.2 Add `validate_report` against facts + `guards.log` activations
- [ ] 2.3 Add tool-sequence post-check (list → permissions → matrix)
- [ ] 2.4 Wire Assembled Reformat pass + one Reflection retry in `run_scan`

## 3. Agent phases and DI

- [ ] 3.1 Split scan vs investigate system prompts; phase allowlists
- [ ] 3.2 Inject `query_fn` into `run_scan` for tests
- [ ] 3.3 Remove prompt-only classification rules superseded by tools/facts

## 4. Tracing and evals

- [ ] 4.1 Extend `ScanMetrics` with tool input/output summaries; fix LangSmith child spans
- [ ] 4.2 Add offline LLM-as-Judge rubric file under `evals/`

## 5. Tests

- [ ] 5.1 Golden tests for classify + assemble (Juan tecnico, Maria real, Luis clean)
- [ ] 5.2 Tests for validate_report, sequence check, guard log
- [ ] 5.3 DI smoke test for `run_scan` with mock `query_fn`
- [ ] 5.4 Run `uv run pytest -q` and fix failures
