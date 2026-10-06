"""Deterministic SOD fixture checks (no LLM)."""

from tools import (
    activity_for,
    change_log_for,
    conflicts_for,
    permissions_for,
    users_by_dept,
)


def test_treasury_users_exclude_credito():
    ids = {u["user_id"] for u in users_by_dept("tesorería")}
    assert ids == {"45892", "78234", "11001"}
    assert "11002" not in ids


def test_juan_critical_create_approve():
    perms = permissions_for("45892")["permissions"]
    hits = conflicts_for(",".join(perms))
    assert any(h["policy"] == "SOD-TES-01" and h["risk"] == "CRITICO" for h in hits)


def test_maria_critical_beneficiary_payment():
    perms = permissions_for("78234")["permissions"]
    hits = conflicts_for(",".join(perms))
    assert any(h["policy"] == "SOD-TES-02" for h in hits)


def test_luis_no_conflict():
    perms = permissions_for("11002")["permissions"]
    assert conflicts_for(",".join(perms)) == []


def test_juan_technical_activity_shape():
    acts = {a["permission"]: a["count_90d"] for a in activity_for("45892")["activity"]}
    assert acts.get("CREATE_ORDER", 0) > 0
    assert acts.get("APPROVE_ORDER", 0) == 0


def test_maria_manual_grant_no_ticket():
    log = change_log_for("78234")["change_log"]
    assert log and log[0]["ticket"] is None


def test_save_activity_roundtrip(tmp_path, monkeypatch):
    import pytest

    import tools

    monkeypatch.setattr(tools, "DATA", tmp_path)
    (tmp_path / "users.json").write_text(
        '[{"user_id": "45892", "name": "Juan", "dept": "x"}]'
    )
    tools.save_activity([["45892", "Juan", "APPROVE_ORDER", "5"]])
    assert tools.activity_rows() == [["45892", "Juan", "APPROVE_ORDER", 5]]
    with pytest.raises(ValueError):
        tools.save_activity([["45892", "Juan", "APPROVE_ORDER", -1]])
