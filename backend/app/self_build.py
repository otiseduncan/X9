from __future__ import annotations

from .approvals import create_approval, load_approval, save_approval
from .brain import now
from .config import SELF_BUILD_PROOF, ensure_runtime


def propose(goal: str) -> dict:
    ensure_runtime()
    stamp = now()
    content = f"\n- {stamp}: approved self-build validation note for goal: {goal}\n"
    return create_approval(
        operation="self-build smoke apply",
        target=str(SELF_BUILD_PROOF),
        files=[str(SELF_BUILD_PROOF)],
        risk="low",
        destructive=False,
        local_mutation=True,
        external_mutation=False,
        preview=f"Append timestamped validation note to {SELF_BUILD_PROOF}",
        rollback="Remove the appended note after separate approval.",
        payload={"kind": "self_build_smoke", "content": content, "goal": goal},
    )


def apply(approval_id: str) -> dict:
    ensure_runtime()
    card = load_approval(approval_id)
    if card.get("status") != "pending":
        return {"status": "blocked", "reason": "duplicate or stale apply blocked"}
    payload = card.get("payload", {})
    if payload.get("kind") != "self_build_smoke":
        return {"status": "blocked", "reason": "wrong approval kind"}
    with SELF_BUILD_PROOF.open("a", encoding="utf-8") as handle:
        handle.write(payload["content"])
    card["status"] = "approved_applied"
    save_approval(card)
    return {"status": "applied", "path": str(SELF_BUILD_PROOF), "no_push": True}


def status() -> dict:
    ensure_runtime()
    return {"proof_file": str(SELF_BUILD_PROOF), "exists": SELF_BUILD_PROOF.exists(), "no_auto_commit": True, "no_auto_push": True}
