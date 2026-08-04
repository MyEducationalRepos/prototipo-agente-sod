## Context

Gradio UI (`ui.py`) uses the default theme. Brand assets: purple/red/gold from Banco Ripley logo (`logo-vector-banco-ripley.webp` in parent repo). Classroom demo needs on-brand look.

## Goals / Non-Goals

**Goals:**

- Gradio theme with Ripley purple as primary, red/gold accents, light background.
- Header with logo (or branded title if logo path fails).
- Keep Spanish labels.

**Non-Goals:**

- Agent logic, LangSmith, dark mode, full brand-manual typography.

## Decisions

1. **`gr.themes.Soft` + custom `Color` hues** over raw CSS-only  
   Fits Gradio 6; primary buttons pick up purple. Small CSS for gold/red accent bar under header.

2. **Copy logo into `assets/`**  
   Prototype stays self-contained. Source: parent `logo-vector-banco-ripley.webp`.

3. **Palette (prototype)**  
   - Primary purple: `#5F2D87`  
   - Accent red: `#E3262E`  
   - Accent gold: `#FFB81C`  
   - Background: `#FFFEFB`  
   - Text: `#030303`

4. **Keep `gr.Interface`**  
   Theme + `css=` / HTML header via Blocks wrapper only if Interface cannot show logo; prefer minimal Blocks with same fn.

## Risks / Trade-offs

- [Gradio theme ignores some hex] → Use `gr.themes.Color` ramp or Soft + `set()`.
- [Logo missing] → Fall back to purple title "banco ripley".
- [Brand purple ≈ AI-default purple] → Pair with red/gold bar so it reads Ripley, not generic AI UI.

## Migration Plan

N/A. Rollback: revert `ui.py` and remove `assets/`.

## Open Questions

- None for v0.
