"""Minimal Gradio UI for SOD agent (Banco Ripley brand)."""

from __future__ import annotations

import asyncio
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from agent import DEFAULT_PROMPT, run_scan
from tools import activity_rows, change_rows, matrix_rows, save_activity, user_rows

EXAMPLES = [
    DEFAULT_PROMPT,
    "Investiga a María Pérez: ¿cómo obtuvo sus permisos y qué corrección propones?",
    "¿Por qué Juan García tiene un conflicto si nunca aprobó una orden?",
    "¿Ana Soto requiere la misma urgencia que María Pérez? Justifica.",
]

PURPLE = "#5F2D87"
PURPLE_DARK = "#462064"
RED = "#E3262E"
GOLD = "#FFB81C"
BG = "#FFFFFF"
TEXT = "#000000"

ASSETS = Path(__file__).parent / "assets"

CSS = f"""
:root, .dark, .gradio-container {{
  color-scheme: light !important;
  --body-text-color: {TEXT} !important;
  --block-label-text-color: {TEXT} !important;
  --block-title-text-color: {PURPLE} !important;
  --neutral-950: {TEXT} !important;
  --neutral-900: {TEXT} !important;
  --neutral-800: {TEXT} !important;
  --neutral-700: #111111 !important;
  --neutral-600: #222222 !important;
}}
.gradio-container {{
  background: {BG} !important;
  color: {TEXT} !important;
}}
.gradio-container label,
.gradio-container span,
.gradio-container p,
.gradio-container li,
.gradio-container h1,
.gradio-container h2,
.gradio-container h3,
.gradio-container h4,
.gradio-container strong,
.gradio-container em,
.gradio-container code,
.gradio-container pre,
.gradio-container .prose,
.gradio-container .prose *,
.gradio-container textarea,
.gradio-container input {{
  color: {TEXT} !important;
  opacity: 1 !important;
}}
.gradio-container textarea,
.gradio-container input {{
  background: #FFFFFF !important;
  border: 1px solid #64748B !important;
}}
.ripley-bar {{
  height: 6px;
  width: 100%;
  border-radius: 2px;
  background: linear-gradient(
    90deg,
    {RED} 0%,
    {RED} 50%,
    {GOLD} 50%,
    {GOLD} 68%,
    {PURPLE} 68%,
    {PURPLE} 100%
  );
  margin: 0.4rem 0 1rem 0;
}}
.ripley-title {{
  color: {PURPLE} !important;
  font-weight: 800;
  margin: 0 0 0.35rem 0;
  font-size: 1.6rem;
}}
.ripley-sub {{
  color: {TEXT} !important;
  font-weight: 600;
  margin: 0 0 0.75rem 0;
}}
.ripley-status {{
  color: {TEXT} !important;
  background: #F3EAF8;
  border: 2px solid {PURPLE};
  border-radius: 8px;
  padding: 0.75rem 1rem;
  font-weight: 700;
  font-size: 1rem;
  margin: 0.5rem 0 1rem 0;
}}
.ripley-status-run {{
  background: #FFF4E5;
  border-color: {GOLD};
  border-width: 3px;
  font-size: 1.1rem;
  box-shadow: 0 0 0 3px rgba(255, 184, 28, 0.35);
  animation: ripley-pulse 1.2s ease-in-out infinite;
}}
.ripley-status-run::before {{
  content: "⏳ ";
}}
.ripley-report {{
  color: {TEXT} !important;
  background: #FFFFFF;
  border: 2px solid #334155;
  border-radius: 8px;
  padding: 1rem 1.1rem;
  font-size: 15px;
  line-height: 1.55;
  font-weight: 500;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: ui-sans-serif, system-ui, -apple-system, sans-serif;
}}
.ripley-report *,
.ripley-report table,
.ripley-report thead,
.ripley-report tbody,
.ripley-report tr,
.ripley-report th,
.ripley-report td {{
  color: {TEXT} !important;
  opacity: 1 !important;
  border-color: #334155 !important;
}}
@keyframes ripley-pulse {{
  0%, 100% {{ opacity: 1; }}
  50% {{ opacity: 0.75; }}
}}
"""


def _ripley_theme() -> gr.themes.Base:
    purple = gr.themes.Color(
        c50="#F7F0FB",
        c100="#EBD9F5",
        c200="#D4B3E8",
        c300="#B888D6",
        c400="#8E55B0",
        c500=PURPLE,
        c600="#542678",
        c700=PURPLE_DARK,
        c800="#35184C",
        c900="#241034",
        c950="#160A20",
        name="ripley_purple",
    )
    return gr.themes.Default(
        primary_hue=purple,
        secondary_hue=purple,
        neutral_hue="slate",
        font=gr.themes.GoogleFont("Nunito Sans"),
    ).set(
        body_background_fill=BG,
        body_text_color=TEXT,
        block_label_text_color=TEXT,
        block_title_text_color=PURPLE,
        block_background_fill="#FFFFFF",
        input_background_fill="#FFFFFF",
        button_primary_background_fill=PURPLE,
        button_primary_background_fill_hover=PURPLE_DARK,
        button_primary_text_color="#FFFFFF",
        button_secondary_text_color=TEXT,
    )


def _run(prompt: str) -> str:
    load_dotenv()
    return asyncio.run(run_scan(prompt.strip() or DEFAULT_PROMPT))


def _estado_ejecutando():
    return (
        '<p class="ripley-status ripley-status-run">'
        "Ejecutando el agente SOD… Puede tardar unos 30 segundos. "
        "No cierre esta ventana.</p>",
        gr.update(interactive=False, value="⏳ Ejecutando…"),
        gr.update(interactive=False),
    )


def _estado_listo():
    return (
        '<p class="ripley-status">Listo.</p>',
        gr.update(interactive=True, value="Ejecutar"),
        gr.update(interactive=True),
    )


def _guardar_actividad(rows: list[list]) -> list[list]:
    try:
        save_activity(rows)
    except (TypeError, ValueError):
        raise gr.Error("Usos 90 días debe ser un número entero mayor o igual a 0.")
    gr.Info("Actividad guardada. Ejecute de nuevo el agente.")
    return activity_rows()


def main() -> None:
    with gr.Blocks(title="SOD Tesorería — Banco Ripley") as ui:
        gr.HTML('<div class="ripley-bar"></div>')
        gr.HTML(
            '<h1 class="ripley-title">SOD Tesorería</h1>'
            '<p class="ripley-sub">Asistente que revisa conflictos de segregación '
            "de funciones (SOD) con evidencia de IAM, uso y tickets.</p>"
        )
        estado = gr.HTML('<p class="ripley-status">Listo.</p>')
        pregunta = gr.Textbox(label="Pregunta", value=DEFAULT_PROMPT, lines=2)
        gr.Examples(EXAMPLES, inputs=pregunta, label="Preguntas de ejemplo")
        with gr.Row():
            btn_run = gr.Button("Ejecutar", variant="primary")
            btn_clear = gr.Button("Limpiar")
        reporte = gr.Markdown(label="Reporte", elem_classes=["ripley-report"])

        with gr.Accordion("Evidencias (datos de demo)", open=False):
            gr.Dataframe(
                matrix_rows(),
                headers=["Permiso A", "Permiso B", "Riesgo", "Política"],
                label="Matriz SOD: pares prohibidos",
                interactive=False,
            )
            gr.Dataframe(
                user_rows(),
                headers=["ID", "Nombre", "Área", "Permisos IAM"],
                label="Usuarios y permisos IAM",
                interactive=False,
            )
            gr.Dataframe(
                change_rows(),
                headers=["ID", "Fecha", "Evento", "Permisos", "Ticket", "Compliance"],
                label="Historial de cambios de acceso",
                interactive=False,
            )
            actividad = gr.Dataframe(
                activity_rows(),
                headers=["ID", "Nombre", "Permiso", "Usos 90 días"],
                datatype=["str", "str", "str", "number"],
                label="Actividad 90 días (editable: cambie un número y guarde)",
                type="array",
                interactive=True,
            )
            gr.Button("Guardar actividad").click(
                _guardar_actividad, inputs=actividad, outputs=actividad
            )

        btn_run.click(
            fn=_estado_ejecutando,
            outputs=[estado, btn_run, btn_clear],
            show_progress="full",
        ).then(
            fn=_run,
            inputs=pregunta,
            outputs=reporte,
            show_progress="full",
        ).then(
            fn=_estado_listo,
            outputs=[estado, btn_run, btn_clear],
        )
        btn_clear.click(
            fn=lambda: (
                DEFAULT_PROMPT,
                "",
                '<p class="ripley-status">Listo.</p>',
            ),
            outputs=[pregunta, reporte, estado],
        )

    ui.queue()
    ui.launch(
        server_name="127.0.0.1",
        server_port=7860,
        theme=_ripley_theme(),
        css=CSS,
        # Force light theme: a dark OS theme hid labels on class laptops.
        head="<script>if (!location.search.includes('__theme')) "
        "location.replace('?__theme=light')</script>",
        allowed_paths=[str(ASSETS)],
    )


if __name__ == "__main__":
    main()
