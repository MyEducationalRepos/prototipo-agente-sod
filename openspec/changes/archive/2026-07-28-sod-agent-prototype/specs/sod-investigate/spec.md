## ADDED Requirements

### Requirement: Trace permission origin

The system SHALL expose a change-log tool so the agent can report when conflicting permissions were assigned for a given user.

#### Scenario: Promotion without compliance review

- **WHEN** the agent investigates a conflicted user and change log shows a promotion grant without compliance review
- **THEN** the agent cites that assignment event in its analysis

#### Scenario: Missing ticket

- **WHEN** change log shows a manual grant with no access-request ticket
- **THEN** the agent states that no ticket was found
