"""SOD tools: read fixtures + evaluate conflict matrix."""

from __future__ import annotations

import json
from pathlib import Path

from claude_agent_sdk import create_sdk_mcp_server, tool

DATA = Path(__file__).parent / "data"


def _load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _text(payload) -> dict:
    return {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]
    }


def users_by_dept(dept: str = "") -> list:
    users = _load("users.json")
    dept = (dept or "").strip()
    if dept:
        return [u for u in users if u["dept"] == dept]
    return users


def permissions_for(user_id: str) -> dict:
    uid = str(user_id)
    return {"user_id": uid, "permissions": _load("permissions.json").get(uid, [])}


def conflicts_for(permissions_csv: str) -> list:
    held = {p.strip() for p in (permissions_csv or "").split(",") if p.strip()}
    return [
        row
        for row in _load("sod_matrix.json")
        if row["perm_a"] in held and row["perm_b"] in held
    ]


def activity_for(user_id: str) -> dict:
    uid = str(user_id)
    return {"user_id": uid, "activity": _load("activity.json").get(uid, [])}


def change_log_for(user_id: str) -> dict:
    uid = str(user_id)
    return {"user_id": uid, "change_log": _load("change_log.json").get(uid, [])}


def matrix_rows() -> list[list]:
    return [
        [r["perm_a"], r["perm_b"], r["risk"], r["policy"]]
        for r in _load("sod_matrix.json")
    ]


def user_rows() -> list[list]:
    perms = _load("permissions.json")
    return [
        [u["user_id"], u["name"], u["dept"], ", ".join(perms.get(u["user_id"], []))]
        for u in _load("users.json")
    ]


def change_rows() -> list[list]:
    return [
        [
            uid,
            e["date"],
            e["event"],
            ", ".join(e["perms_granted"]),
            e["ticket"] or "sin ticket",
            "sí" if e["compliance_review"] else "no",
        ]
        for uid, events in _load("change_log.json").items()
        for e in events
    ]


def activity_rows() -> list[list]:
    names = {u["user_id"]: u["name"] for u in _load("users.json")}
    return [
        [uid, names.get(uid, ""), a["permission"], a["count_90d"]]
        for uid, acts in _load("activity.json").items()
        for a in acts
    ]


def save_activity(rows: list[list]) -> None:
    """Persist rows [user_id, name, permission, count]. ValueError on bad counts."""
    out: dict[str, list] = {}
    for uid, _name, perm, count in rows:
        n = int(count)
        if n < 0:
            raise ValueError(count)
        out.setdefault(str(uid), []).append({"permission": perm, "count_90d": n})
    (DATA / "activity.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


@tool("list_users", "Lista usuarios; filtra por dept (ej. tesorería)", {"dept": str})
async def list_users(args):
    return _text(users_by_dept(args.get("dept") or ""))


@tool("get_permissions", "Obtiene permisos IAM de un user_id", {"user_id": str})
async def get_permissions(args):
    return _text(permissions_for(args["user_id"]))


@tool(
    "check_sod_matrix",
    "Detecta conflictos SOD. Pasa permisos separados por coma en permissions_csv.",
    {"permissions_csv": str},
)
async def check_sod_matrix(args):
    return _text(conflicts_for(args.get("permissions_csv") or ""))


@tool("get_activity", "Conteos de uso de permisos en últimos 90 días", {"user_id": str})
async def get_activity(args):
    return _text(activity_for(args["user_id"]))


@tool(
    "get_change_log", "Historial de asignación de permisos y tickets", {"user_id": str}
)
async def get_change_log(args):
    return _text(change_log_for(args["user_id"]))


def build_server():
    return create_sdk_mcp_server(
        name="sod",
        version="0.1.0",
        tools=[
            list_users,
            get_permissions,
            check_sod_matrix,
            get_activity,
            get_change_log,
        ],
    )
