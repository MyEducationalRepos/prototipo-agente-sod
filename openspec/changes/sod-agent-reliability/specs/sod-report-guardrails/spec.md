## ADDED Requirements

### Requirement: Validate report against facts

The system SHALL validate the Spanish report (or its structured form) against the assembled facts payload before returning it to the auditor.

#### Scenario: Mismatched tipo fails validation

- **WHEN** the report labels a conflict `real` but facts say `tecnico`
- **THEN** validation fails and a guardrail activation is logged

#### Scenario: Unknown conflict fails validation

- **WHEN** the report names a permission pair absent from facts
- **THEN** validation fails

### Requirement: Single reflection retry

The system SHALL attempt at most one regeneration of the report when validation fails, supplying the critique and the original facts.

#### Scenario: One retry then surface error

- **WHEN** the first reformat fails validation and the retry also fails
- **THEN** the system returns an error that validation failed and does not retry again

### Requirement: Guardrail activation log

The system SHALL append each guardrail activation (reason and timestamp) to a local log file.

#### Scenario: Log line on failure

- **WHEN** validation fails
- **THEN** a line is written to the guardrail log with the failure reason
