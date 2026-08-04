## ADDED Requirements

### Requirement: Emit LangSmith parent run per scan

When LangSmith is configured, the system SHALL create one parent trace for each `run_scan` invocation named for the SOD agent run.

#### Scenario: Tracing enabled

- **WHEN** `LANGSMITH_TRACING` is enabled and `LANGSMITH_API_KEY` is set
- **THEN** a parent run appears in the configured LangSmith project after a successful scan

#### Scenario: Tracing disabled

- **WHEN** LangSmith env is not configured
- **THEN** the scan still completes and no error is raised due to missing LangSmith

### Requirement: Record cost and latency

The system SHALL attach scan cost in USD and duration in milliseconds from the Agent SDK `ResultMessage` to the LangSmith parent run (or equivalent metadata).

#### Scenario: Cost and latency present

- **WHEN** `ResultMessage` includes `total_cost_usd` and `duration_ms`
- **THEN** those values are visible on the LangSmith run metadata or usage fields

### Requirement: Record tools used

The system SHALL record each tool invoked during the scan (from `ToolUseBlock` names) as child tool spans or structured metadata on the parent run.

#### Scenario: SOD tools appear in trace

- **WHEN** the agent calls MCP SOD tools such as `mcp__sod__list_users` or `mcp__sod__check_sod_matrix`
- **THEN** those tool names appear in the LangSmith trace for that run

#### Scenario: Tracing failure does not break scan

- **WHEN** LangSmith upload fails (network or API error)
- **THEN** the user still receives the SOD report and the process does not crash
