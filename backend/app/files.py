from __future__ import annotations

from .approvals import create_approval, load_approval, save_approval
from .security import contains_secret, redact, resolve_workspace_path


def inspect_file(path: str) -> dict:
    resolved = resolve_workspace_path(path)
    if not resolved.exists():
        return {"exists": False, "path": str(resolved)}
    if resolved.is_dir():
        return {"exists": True, "path": str(resolved), "type": "directory", "children": [p.name for p in resolved.iterdir()][:200]}
    text = resolved.read_text(encoding="utf-8", errors="replace")
    return {"exists": True, "path": str(resolved), "type": "file", "size": resolved.stat().st_size, "preview": redact(text[:4000])}


def write_preview(path: str, content: str) -> dict:
    resolved = resolve_workspace_path(path)
    return create_approval(
        operation="write file",
        target=str(resolved),
        files=[str(resolved)],
        risk="medium",
        destructive=resolved.exists(),
        local_mutation=True,
        external_mutation=False,
        preview=f"Write {len(content)} characters to {resolved}",
        rollback="Restore previous file content from git or backup if available.",
        payload={"kind": "write_file", "path": str(resolved), "content": content},
    )


def apply_write(approval_id: str) -> dict:
    card = load_approval(approval_id)
    if card.get("status") != "pending":
        return {"status": "blocked", "reason": "approval already used"}
    payload = card.get("payload", {})
    if payload.get("kind") != "write_file":
        return {"status": "blocked", "reason": "wrong approval kind"}
    content = payload.get("content", "")
    if contains_secret(content):
        return {"status": "blocked", "reason": "secret content refused"}
    target = resolve_workspace_path(payload["path"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    card["status"] = "approved_applied"
    save_approval(card)
    return {"status": "applied", "path": str(target)}
