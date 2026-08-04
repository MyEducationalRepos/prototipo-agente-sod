## ADDED Requirements

### Requirement: Apply Ripley brand colors

The Gradio UI SHALL use Banco Ripley brand colors: purple primary actions, light background, and visible red and gold accent styling in the header area.

#### Scenario: Primary action uses purple

- **WHEN** a user opens the SOD UI
- **THEN** the primary action button (Ejecutar) uses the Ripley purple brand color (not the Gradio default orange/blue)

#### Scenario: Accent bar present

- **WHEN** the UI header is shown
- **THEN** a red-gold-purple accent strip or equivalent brand accent is visible near the title/logo

### Requirement: Show bank identity

The UI SHALL display Banco Ripley identity via logo image and/or branded title text in Spanish context.

#### Scenario: Logo or branded title

- **WHEN** the UI loads
- **THEN** the header shows the Banco Ripley logo if the asset exists, otherwise a branded title containing "ripley"

### Requirement: Preserve Spanish controls

The UI SHALL keep Spanish control labels: Pregunta, Ejecutar, Limpiar, and Reporte.

#### Scenario: Labels unchanged

- **WHEN** the themed UI is launched
- **THEN** submit and clear controls remain labeled Ejecutar and Limpiar
