from __future__ import annotations

import subprocess

from .approvals import create_approval
from .config import GITHUB_REPO, ROOT
from .security import redact


def status() -> dict:
    def run(args: list[str]) -> str:
        try:
            result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=8, check=False)
            return redact((result.stdout + result.stderr).strip())
        except Exception as exc:  # noqa: BLE001
            return str(exc)

    return {
        "repo": GITHUB_REPO,
        "git_status": run(["git", "status", "--short"]),
        "branch": run(["git", "branch", "--show-current"]),
        "remote": run(["git", "remote", "-v"]),
        "authenticated": "unknown",
        "note": "GitHub mutations require point-click approval.",
    }


def push_preview() -> dict:
    return create_approval(
        operation="git push",
        target=GITHUB_REPO,
        files=[],
        risk="high",
        destructive=False,
        local_mutation=False,
        external_mutation=True,
        preview="git push origin current-branch",
        rollback="Create a revert commit or force-with-lease only after separate approval.",
        payload={"kind": "github_push"},
    )


def pull_preview() -> dict:
    return create_approval(
        operation="git pull",
        target=GITHUB_REPO,
        files=[],
        risk="medium",
        destructive=False,
        local_mutation=True,
        external_mutation=False,
        preview="git pull --ff-only",
        rollback="Use git reflog/reset only after separate approval.",
        payload={"kind": "github_pull"},
    )
