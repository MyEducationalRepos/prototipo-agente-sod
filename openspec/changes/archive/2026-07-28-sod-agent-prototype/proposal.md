## Why

Manual SOD (segregation of duties) audits take weeks. This change delivers a small Claude Agent SDK prototype that detects treasury role conflicts from mock data, so auditors can demo automated scanning fast.

## What Changes

- Add a pure-agent CLI that uses Anthropic Claude Agent SDK (`query`, `@tool`, in-process MCP).
- Add a minimal Gradio UI (prompt + report) on localhost.
- Add short JSON fixtures (users, permissions, SOD matrix, activity, change log).
- Agent alone decides tool order; tools only read data and evaluate the matrix.
- Scope: HU-001 + light HU-002 (technical vs real conflict, permission origin).
- Out of scope: HU-003 weekly report, HU-004 exceptions, DB, remediation writes.

## Capabilities

### New Capabilities

- `sod-scan`: Detect SOD conflicts from fixtures; classify technical vs real via activity.
- `sod-investigate`: Trace permission assignment via change log for a conflicted user.

### Modified Capabilities

- (none)

## Impact

- New package under `prototipo/` (Python + `uv` + `claude-agent-sdk` + Gradio).
- Requires `ANTHROPIC_API_KEY`.
- Source stories: `user-stories.md` (HU-001, HU-002 partial).
- UI: `ui.py` on `http://127.0.0.1:7860`.
