from __future__ import annotations

import os
from pathlib import Path


ROOT = Path(os.environ.get("X9_ROOT", Path(__file__).resolve().parents[2])).resolve()
RUNTIME = ROOT / "runtime"
KNOWLEDGE = ROOT / "knowledge"
SELF_BUILD_PROOF = RUNTIME / "self_build_smoke" / "approved_apply_proof.md"
GITHUB_REPO = os.environ.get("X9_GITHUB_REPO", "https://github.com/otiseduncan/X9")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("X9_DEFAULT_MODEL", "qwen3:8b")
REASONING_MODEL = os.environ.get("X9_REASONING_MODEL", "qwen3:14b")
FALLBACK_MODEL = os.environ.get("X9_FALLBACK_MODEL", "qwen3:1.7b")
EMBEDDING_MODEL = os.environ.get("X9_EMBEDDING_MODEL", "nomic-embed-text:latest")
BLOCKED_MODELS = {"qwen3-coder:30b"}


def ensure_runtime() -> None:
    RUNTIME.mkdir(parents=True, exist_ok=True)
    (RUNTIME / "approvals").mkdir(parents=True, exist_ok=True)
    SELF_BUILD_PROOF.parent.mkdir(parents=True, exist_ok=True)
    if not SELF_BUILD_PROOF.exists():
        SELF_BUILD_PROOF.write_text("# XV9 self-build smoke proof\n\nNo approved applies yet.\n", encoding="utf-8")
