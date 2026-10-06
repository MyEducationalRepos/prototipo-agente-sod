"""Claude Agent SDK options and runner for SOD scan."""

from __future__ import annotations

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    query,
)

from tools import build_server
from tracing import ScanMetrics, format_metrics_footer, publish_scan_trace

SYSTEM = """Eres auditor SOD (segregación de funciones) de tesorería en ChileBankCorp.
Escribe todo en español de Chile, también los avances entre herramientas. Nunca en inglés.

Usa solo las herramientas sod. Orden típico:
1) list_users (dept=tesorería; vacío si preguntan por una persona)
2) get_permissions por usuario
3) check_sod_matrix con permissions_csv (permisos separados por coma)
4) si hay conflicto: get_activity y get_change_log

Reglas:
- Tipo "real" si ambos permisos del par tienen count_90d > 0; si no, "técnico".
- Origen: evento, fecha, ticket (o "sin ticket") y si hubo revisión de compliance.
- Usa solo datos de las herramientas. No inventes.

Informe final, breve, para auditores (no técnicos):
1) Tabla: Usuario | Permisos en conflicto | Riesgo | Política | Tipo | Origen | Acción sugerida
2) Prioridad: qué remediar primero y por qué, en dos frases como máximo."""

DEFAULT_PROMPT = "Detecta conflictos SOD en tesorería y dime qué remediar primero."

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

    user_prompt = prompt or DEFAULT_PROMPT
    final = ""
    errors: list[str] = []
    tools: list[str] = []
    result_msg: ResultMessage | None = None

    async for message in query(prompt=user_prompt, options=build_options()):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    tools.append(block.name)
                elif isinstance(block, TextBlock) and block.text.strip():
                    final = block.text.strip()
        elif isinstance(message, ResultMessage):
            result_msg = message
            if message.is_error:
                errors.append(f"[error] {message.result}")

    if errors:
        report = "\n".join(errors)
    else:
        report = final or "(sin respuesta)"

    metrics = ScanMetrics(
        tools=tools,
        cost_usd=result_msg.total_cost_usd if result_msg else None,
        duration_ms=result_msg.duration_ms if result_msg else None,
        duration_api_ms=result_msg.duration_api_ms if result_msg else None,
        num_turns=result_msg.num_turns if result_msg else None,
    )
    publish_scan_trace(user_prompt, report, metrics)
    footer = format_metrics_footer(metrics)
    if footer and not errors:
        report = f"{report}\n\n---\n{footer}"
    return report
