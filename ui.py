"""Minimal Gradio UI for SOD agent."""

from __future__ import annotations

import asyncio

import gradio as gr
from dotenv import load_dotenv

from agent import DEFAULT_PROMPT, run_scan


def _run(prompt: str) -> str:
    load_dotenv()
    return asyncio.run(run_scan(prompt.strip() or DEFAULT_PROMPT))


def main() -> None:
    ui = gr.Interface(
        fn=_run,
        inputs=gr.Textbox(label="Pregunta", value=DEFAULT_PROMPT, lines=3),
        outputs=gr.Markdown(label="Reporte"),
        title="SOD Tesorería",
        description="Agente de segregación de funciones (Claude Agent SDK).",
        flagging_mode="never",
        submit_btn="Ejecutar",
        clear_btn="Limpiar",
    )
    ui.launch(server_name="127.0.0.1", server_port=7860)


if __name__ == "__main__":
    main()
