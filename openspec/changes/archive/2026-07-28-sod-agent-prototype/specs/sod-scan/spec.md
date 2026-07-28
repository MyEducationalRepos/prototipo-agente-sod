## ADDED Requirements

### Requirement: Detect treasury SOD conflicts

The system SHALL expose tools so the agent can list treasury users, read their permissions, and evaluate them against a predefined SOD conflict matrix.

#### Scenario: Critical create vs approve conflict

- **WHEN** a user holds both `CREATE_ORDER` and `APPROVE_ORDER`
- **THEN** the agent reports a CRITICAL conflict naming both permissions

#### Scenario: Clean user

- **WHEN** a user has no conflicting permission pair per the matrix
- **THEN** the agent does not report a SOD violation for that user

### Requirement: Classify technical vs real

The system SHALL let the agent use activity data (last 90 days) to classify each conflict as technical (permissions only) or real (both sides used).

#### Scenario: Technical violation

- **WHEN** a user holds a conflicting pair but activity shows at most one side used in 90 days
- **THEN** the agent labels the conflict as technical

#### Scenario: Real violation

- **WHEN** activity shows the user exercised both sides of a CRITICAL pair in 90 days
- **THEN** the agent labels the conflict as real
