"""Tests for LangSmith helpers (no network)."""

from tracing import ScanMetrics, format_metrics_footer, tracing_enabled


def test_footer_spanish_labels():
    text = format_metrics_footer(
        ScanMetrics(
            tools=[
                "ToolSearch",
                "mcp__sod__list_users",
                "mcp__sod__get_permissions",
                "mcp__sod__get_permissions",
            ],
            cost_usd=0.012345,
            duration_ms=31600,
            num_turns=4,
        )
    )
    assert "Directorio de usuarios (1) · Permisos IAM (2)" in text
    assert "Tiempo: 32 s · Costo: USD 0,012" in text
    assert "mcp__" not in text and "ToolSearch" not in text


def test_tracing_disabled_without_env(monkeypatch):
    monkeypatch.delenv("LANGSMITH_TRACING", raising=False)
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    assert tracing_enabled() is False


def test_tracing_requires_both(monkeypatch):
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    assert tracing_enabled() is False
    monkeypatch.setenv("LANGSMITH_API_KEY", "x")
    assert tracing_enabled() is True
