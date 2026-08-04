"""Tests for LangSmith helpers (no network)."""

from tracing import ScanMetrics, format_metrics_footer, tracing_enabled


def test_footer_spanish_labels():
    text = format_metrics_footer(
        ScanMetrics(
            tools=["mcp__sod__list_users", "mcp__sod__check_sod_matrix"],
            cost_usd=0.012345,
            duration_ms=1234,
            num_turns=4,
        )
    )
    assert "Costo" in text
    assert "Latencia" in text
    assert "Herramientas" in text
    assert "mcp__sod__list_users" in text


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
