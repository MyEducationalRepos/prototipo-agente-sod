"""LangSmith tracing for SOD scans (optional, fail-soft)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass
class ScanMetrics:
    tools: list[str] = field(default_factory=list)
    cost_usd: float | None = None
    duration_ms: int | None = None
    duration_api_ms: int | None = None
    num_turns: int | None = None


def tracing_enabled() -> bool:
    flag = (os.getenv("LANGSMITH_TRACING") or "").strip().lower()
    if flag not in {"1", "true", "yes", "on"}:
        return False
    return bool((os.getenv("LANGSMITH_API_KEY") or "").strip())


def format_metrics_footer(metrics: ScanMetrics) -> str:
    tools = ", ".join(metrics.tools) if metrics.tools else "(ninguna)"
    cost = (
        f"USD {metrics.cost_usd:.6f}"
        if metrics.cost_usd is not None
        else "n/d"
    )
    lat = (
        f"{metrics.duration_ms} ms"
        if metrics.duration_ms is not None
        else "n/d"
    )
    turns = str(metrics.num_turns) if metrics.num_turns is not None else "n/d"
    return (
        "### Métricas\n"
        f"- Costo: {cost}\n"
        f"- Latencia: {lat}\n"
        f"- Turnos: {turns}\n"
        f"- Herramientas: {tools}"
    )


def publish_scan_trace(prompt: str, report: str, metrics: ScanMetrics) -> None:
    """Post parent + tool child spans to LangSmith. Never raises."""
    if not tracing_enabled():
        return
    try:
        from langsmith.run_trees import RunTree

        project = (os.getenv("LANGSMITH_PROJECT") or "sod-agent-prototype").strip()
        parent = RunTree(
            name="sod_scan",
            run_type="chain",
            inputs={"prompt": prompt},
            project_name=project,
            extra={
                "metadata": {
                    "duration_ms": metrics.duration_ms,
                    "duration_api_ms": metrics.duration_api_ms,
                    "num_turns": metrics.num_turns,
                    "tools": list(metrics.tools),
                }
            },
        )
        parent.post()

        for name in metrics.tools:
            child = parent.create_child(
                name=name,
                run_type="tool",
                inputs={"tool": name},
            )
            child.post()
            child.end(outputs={"status": "called"})
            child.patch()

        if metrics.cost_usd is not None:
            parent.extra = parent.extra or {}
            meta = parent.extra.setdefault("metadata", {})
            meta["total_cost_usd"] = metrics.cost_usd
            try:
                parent.usage_metadata = {"total_cost": float(metrics.cost_usd)}
            except Exception:
                pass

        parent.end(
            outputs={
                "report_preview": report[:1500],
                "cost_usd": metrics.cost_usd,
                "duration_ms": metrics.duration_ms,
                "duration_api_ms": metrics.duration_api_ms,
                "num_turns": metrics.num_turns,
                "tools": list(metrics.tools),
            }
        )
        parent.patch()
    except Exception:
        return
