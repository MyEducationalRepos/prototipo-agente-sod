## Why

The Gradio UI uses the default theme. For a Banco Ripley classroom demo, the interface must look on-brand so auditors recognize the bank identity at first glance.

## What Changes

- Apply a Gradio theme using Banco Ripley brand colors (purple primary, red and gold accents, light neutral background).
- Show the Banco Ripley logo (or brand title styling) in the UI header.
- Keep Spanish labels (Ejecutar / Limpiar / Pregunta).
- Out of scope: redesign of agent logic, new pages, dark mode, full brand manual compliance beyond color + logo.

## Capabilities

### New Capabilities

- `ripley-ui-brand`: Gradio UI presents Ripley brand colors and logo for the SOD demo.

### Modified Capabilities

- (none)

## Impact

- Files: `ui.py` (theme + header); optional copy of `logo-vector-banco-ripley.webp` into `prototipo/assets/`.
- Dependency: existing Gradio (theme API). No new packages required.
- Agent CLI (`main.py`) unchanged.
