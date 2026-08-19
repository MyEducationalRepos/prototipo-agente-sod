## MODIFIED Requirements

### Requirement: Tool spans include call detail

Each tool child span in the LangSmith trace SHALL include the tool name and a summary of call inputs. When tool results are available in the agent message stream, the span SHALL also include a result summary.

#### Scenario: Tool span with inputs

- **WHEN** the agent invokes a tool during a traced scan
- **THEN** the corresponding LangSmith child span records the tool name and input summary

#### Scenario: Stub status insufficient

- **WHEN** tracing is enabled
- **THEN** child spans MUST NOT use only `{"status":"called"}` as the sole output without inputs
