## ADDED Requirements

### Requirement: Deterministic conflict classification

The system SHALL expose a tool or helper that classifies each SOD conflict pair as `tecnico` or `real` using activity counts for the last 90 days, without LLM judgment.

#### Scenario: Technical when one side unused

- **WHEN** a user holds a conflicting pair and activity shows at most one side with `count_90d > 0`
- **THEN** classification is `tecnico`

#### Scenario: Real when both sides used

- **WHEN** activity shows both sides of the pair with `count_90d > 0`
- **THEN** classification is `real`

### Requirement: Assembled facts before prose

The system SHALL assemble a structured facts payload (user, permission pair, risk, policy, tipo, origin events) from fixtures/tools before generating the Spanish narrative report.

#### Scenario: Facts include matrix fields

- **WHEN** a conflict is detected for a user
- **THEN** the facts payload includes risk and policy from the SOD matrix and tipo from deterministic classification
