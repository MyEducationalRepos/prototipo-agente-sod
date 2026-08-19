## MODIFIED Requirements

### Requirement: Trace permission origin

The system SHALL expose a change-log tool that can return events limited to permissions involved in a conflict (context minimization). The agent SHALL cite assignment events from that data when reporting origin.

#### Scenario: Promotion without compliance review

- **WHEN** the agent investigates a conflicted user and the minimized change log shows a promotion grant without compliance review
- **THEN** the agent cites that assignment event in its analysis

#### Scenario: Missing ticket

- **WHEN** the minimized change log shows a manual grant with no access-request ticket
- **THEN** the agent states that no ticket was found

## ADDED Requirements

### Requirement: Investigate phase prompt

The system SHALL provide a distinct investigate-oriented system prompt (same agent process, not a second agent) when the run phase is investigate or when origin analysis is requested.

#### Scenario: Investigate prompt active

- **WHEN** `run_scan` is invoked with investigate phase (or equivalent)
- **THEN** the system prompt instructs origin analysis from change-log tools rather than only conflict detection
