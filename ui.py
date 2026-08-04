"""Minimal Gradio UI for SOD agent (Banco Ripley brand)."""

from __future__ import annotations

import asyncio
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from agent import DEFAULT_PROMPT, run_scan

# Palette from Banco Ripley logo / signalética (prototype)
PURPLE = "#5F2D87"
PURPLE_DARK = "#462064"
RED = "#E3262E"
GOLD = "#FFB81C"
BG = "#FFFEFB"
TEXT = "#030303"

ASSETS = Path(__file__).parent / "assets"
LOGO = ASSETS / "logo-banco-ripley.webp"

CSS = f"""
.gradio-container {{
  background: {BG} !important;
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
  font-weight: 700;
  letter-spacing: 0.02em;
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
    return gr.themes.Soft(
        primary_hue=purple,
        secondary_hue=purple,
        neutral_hue="gray",
        font=gr.themes.GoogleFont("Nunito Sans"),
    ).set(
        body_background_fill=BG,
        body_text_color=TEXT,
        button_primary_background_fill=PURPLE,
        button_primary_background_fill_hover=PURPLE_DARK,
        button_primary_text_color="#FFFFFF",
        block_title_text_color=PURPLE,
    )


def _run(prompt: str) -> str:
    load_dotenv()
    return asyncio.run(run_scan(prompt.strip() or DEFAULT_PROMPT))


def main() -> None:
    with gr.Blocks(title="SOD Tesorería — Banco Ripley") as ui:
        if LOGO.is_file():
            gr.Image(
                value=str(LOGO),
                height=56,
                show_label=False,
                container=False,
                buttons=[],
            )
        else:
            gr.HTML(
                '<p class="ripley-title" style="font-size:1.5rem;margin:0">'
                "banco ripley</p>"
            )
        gr.HTML('<div class="ripley-bar"></div>')
        gr.Markdown(
            f'<h2 class="ripley-title" style="margin:0 0 0.25rem 0">SOD Tesorería</h2>'
            f"<p style='color:{TEXT}'>Agente de segregación de funciones "
            f"(Claude Agent SDK).</p>"
        )
        pregunta = gr.Textbox(label="Pregunta", value=DEFAULT_PROMPT, lines=3)
        with gr.Row():
            btn_run = gr.Button("Ejecutar", variant="primary")
            btn_clear = gr.Button("Limpiar")
        reporte = gr.Markdown(label="Reporte")

        btn_run.click(fn=_run, inputs=pregunta, outputs=reporte)
        btn_clear.click(
            fn=lambda: (DEFAULT_PROMPT, ""),
            inputs=None,
            outputs=[pregunta, reporte],
        )

    ui.launch(
        server_name="127.0.0.1",
        server_port=7860,
        theme=_ripley_theme(),
        css=CSS,
        allowed_paths=[str(ASSETS)],
    )


if __name__ == "__main__":
    main()
