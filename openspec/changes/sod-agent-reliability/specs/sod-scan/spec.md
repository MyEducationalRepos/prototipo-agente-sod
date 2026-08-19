## MODIFIED Requirements

### Requirement: Classify technical vs real

The system SHALL classify each conflict as technical or real using deterministic activity evaluation exposed to the agent (tool or helper). The LLM MUST NOT be the sole source of the tipo label.

#### Scenario: Technical violation

- **WHEN** a user holds a conflicting pair but activity shows at most one side used in 90 days
- **THEN** the system labels the conflict as technical via deterministic classification

#### Scenario: Real violation

- **WHEN** activity shows the user exercised both sides of a CRITICAL pair in 90 days
- **THEN** the system labels the conflict as real via deterministic classification

## ADDED Requirements

### Requirement: Scan tool sequence check

The system SHALL verify that core scan tools ran in a valid order before accepting a completed scan report: list users, get permissions, and check SOD matrix must occur before investigation tools when conflicts exist.

#### Scenario: Missing matrix check

- **WHEN** the agent run ends without a successful `check_sod_matrix` call and treasury users were listed
- **THEN** the system records a sequence guardrail failure
