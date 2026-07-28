"""Claude Agent SDK options and runner for SOD scan."""

from __future__ import annotations

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    query,
)

from tools import build_server

SYSTEM = """Eres auditor SOD de tesorería en ChileBankCorp.
Público: auditores chilenos. TODO el texto visible DEBE estar en español de Chile.
Prohibido inglés en narraciones, avances, títulos o el informe final
(nada como "I'll load", "Getting permissions", "Three conflicts").
Si piensas en voz alta entre herramientas, también en español y muy breve, o no digas nada y solo llama herramientas.

Usa solo las herramientas MCP sod. Orden típico:
1) list_users (dept=tesorería)
2) get_permissions por usuario
3) check_sod_matrix con permissions_csv (permisos separados por coma)
4) si hay conflicto: get_activity y get_change_log

Clasifica: técnico (como máximo un lado del par usado en 90d) vs real (ambos lados usados).
Al final entrega UN informe breve en español con: usuario, permisos, riesgo, política, tipo y origen."""

DEFAULT_PROMPT = (
    "Detecta conflictos SOD en tesorería. "
    "Clasifica técnico vs real e incluye origen del permiso. "
    "Responde solo en español."
)

ALLOWED = [
    "mcp__sod__list_users",
    "mcp__sod__get_permissions",
    "mcp__sod__check_sod_matrix",
    "mcp__sod__get_activity",
    "mcp__sod__get_change_log",
]


def _stderr(line: str) -> None:
    if "claude.ai connectors are disabled" in line:
        return
    print(line, end="" if line.endswith("\n") else "\n")


def build_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        system_prompt=SYSTEM,
        mcp_servers={"sod": build_server()},
        allowed_tools=ALLOWED,
        permission_mode="bypassPermissions",
        max_turns=30,
        stderr=_stderr,
    )


async def run_scan(prompt: str | None = None) -> str:
    import os

    if not os.getenv("ANTHROPIC_API_KEY"):
        return (
            "[error] Falta ANTHROPIC_API_KEY. "
            "Copia .env.example a .env y define la clave."
        )
    # Solo el último bloque de texto: evita narraciones intermedias (a menudo en inglés).
    final = ""
    errors: list[str] = []
    async for message in query(prompt=prompt or DEFAULT_PROMPT, options=build_options()):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock) and block.text.strip():
                    final = block.text.strip()
        elif isinstance(message, ResultMessage) and message.is_error:
            errors.append(f"[error] {message.result}")
    if errors:
        return "\n".join(errors)
    return final or "(sin respuesta)"
