from __future__ import annotations

import re
from pathlib import Path

from .config import ROOT

SECRET_PATTERNS = [
    re.compile(r"github_pat_[A-Za-z0-9_]+", re.I),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}", re.I),
    re.compile(r"api[_-]?key\s*[:=]\s*['\"]?[^'\"\s]+", re.I),
    re.compile(r"authorization\s*:\s*bearer\s+[A-Za-z0-9._-]+", re.I),
    re.compile(r"password\s*[:=]\s*['\"]?[^'\"\s]+", re.I),
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----"),
]


def contains_secret(text: str) -> bool:
    return any(pattern.search(text or "") for pattern in SECRET_PATTERNS)


def redact(text: str) -> str:
    output = text or ""
    for pattern in SECRET_PATTERNS:
        output = pattern.sub("[REDACTED_SECRET]", output)
    return output


def resolve_workspace_path(raw: str) -> Path:
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    resolved = candidate.resolve()
    # X:\ is the write boundary by policy; reads default to this repo implementation.
    drive = resolved.drive.lower()
    if drive and drive != ROOT.drive.lower():
        raise ValueError("Path is outside the allowed X drive workspace.")
    return resolved
