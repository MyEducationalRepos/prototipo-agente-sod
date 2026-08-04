## 1. Setup

- [x] 1.1 Add `langsmith` dependency via `uv`
- [x] 1.2 Extend `.env.example` with `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`
- [x] 1.3 Document env + LangSmith project in `README.md` (short section)

## 2. Tracing

- [x] 2.1 Add `tracing.py`: gate on env; start parent run; safe no-op when disabled
- [x] 2.2 In `run_scan`, collect `ToolUseBlock` names and `ResultMessage` cost/latency
- [x] 2.3 Post child tool spans (or metadata list) + attach cost/duration to parent
- [x] 2.4 Swallow LangSmith errors; never fail the scan

## 3. Surface metrics

- [x] 3.1 Append Spanish metrics footer to CLI/UI output (costo, latencia ms, herramientas)

## 4. Smoke

- [x] 4.1 Run one scan with tracing on; confirm run in LangSmith with tools + cost/latency
- [x] 4.2 Run with tracing off; confirm scan still works
