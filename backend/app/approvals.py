from __future__ import annotations

import json
from pathlib import Path

from .brain import now
from .config import RUNTIME, ensure_runtime


def approval_path(approval_id: str) -> Path:
    ensure_runtime()
    return RUNTIME / "approvals" / f"{approval_id}.json"


def create_approval(
    *,
    operation: str,
    target: str,
    files: list[str],
    risk: str,
    destructive: bool,
    local_mutation: bool,
    external_mutation: bool,
    preview: str,
    rollback: str,
    payload: dict,
) -> dict:
    approval_id = f"approval-{int(now_ts())}"
    card = {
        "id": approval_id,
        "operation": operation,
        "target": target,
        "files_affected": files,
        "risk_level": risk,
        "destructive": destructive,
        "local_mutation": local_mutation,
        "external_mutation": external_mutation,
        "command_or_action_preview": preview,
        "rollback_plan": rollback,
        "status": "pending",
        "created_at": now(),
        "payload": payload,
    }
    approval_path(approval_id).write_text(json.dumps(card, indent=2), encoding="utf-8")
    public = dict(card)
    public.pop("payload", None)
    return public


def load_approval(approval_id: str) -> dict:
    path = approval_path(approval_id)
    if not path.exists():
        raise FileNotFoundError("Approval does not exist.")
    return json.loads(path.read_text(encoding="utf-8"))


def save_approval(card: dict) -> None:
    approval_path(card["id"]).write_text(json.dumps(card, indent=2), encoding="utf-8")


def now_ts() -> float:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).timestamp() * 1000
