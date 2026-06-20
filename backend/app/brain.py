from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from .config import KNOWLEDGE, RUNTIME, ensure_runtime
from .security import contains_secret

MEMORY_MISS = "I don’t have a saved memory for that yet."
PROJECT_MISS = "I don’t have a current project state saved yet."
NEXT_STEP_MISS = "I don’t have a next step saved yet."
BLOCKER_MISS = "I don’t have a blocker saved yet."
CHECKPOINT_MISS = "I don’t have a validation checkpoint saved yet."


@dataclass
class Memory:
    id: str
    text: str
    status: str
    created_at: str


class BrainStore:
    def __init__(self) -> None:
        ensure_runtime()
        self.memory_path = RUNTIME / "memories.json"
        self.continuity_path = RUNTIME / "continuity.json"
        self.events_path = RUNTIME / "brain_events.jsonl"
        self.memories = self._load_json(self.memory_path, [])
        self.continuity = self._load_json(self.continuity_path, {})

    def _load_json(self, path: Path, default):
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return default

    def _save(self) -> None:
        self.memory_path.write_text(json.dumps(self.memories, indent=2), encoding="utf-8")
        self.continuity_path.write_text(json.dumps(self.continuity, indent=2), encoding="utf-8")

    def event(self, kind: str, payload: dict) -> None:
        line = json.dumps({"at": now(), "kind": kind, "payload": payload}, ensure_ascii=False)
        with self.events_path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    def remember(self, text: str, source: str = "manual") -> dict:
        if contains_secret(text):
            self.event("memory_blocked_secret", {"source": source})
            return {"status": "blocked", "reason": "secret"}
        sensitive_terms = ["medical", "health", "legal", "financial", "ssn", "address"]
        status = "pending" if any(term in text.lower() for term in sensitive_terms) else "approved"
        memory = Memory(id=f"mem-{len(self.memories)+1}", text=text, status=status, created_at=now())
        self.memories.append(asdict(memory))
        self._save()
        self.event("memory_created", {"id": memory.id, "status": status, "source": source})
        return asdict(memory)

    def retrieve(self, query: str) -> str:
        q = query.lower()
        approved = [m for m in self.memories if m.get("status") == "approved"]
        for memory in reversed(approved):
            text = memory.get("text", "")
            if q in text.lower() or any(word and word in text.lower() for word in q.split()):
                return text
        return MEMORY_MISS

    def forget(self, query: str) -> dict:
        q = query.lower()
        changed = 0
        for memory in self.memories:
            text = memory.get("text", "").lower()
            if q in text or any(word and word in text for word in q.split()):
                memory["status"] = "deleted"
                changed += 1
        self._save()
        self.event("memory_deleted", {"query": query, "count": changed})
        return {"deleted": changed}

    def set_continuity(self, key: str, value: str) -> dict:
        self.continuity[key] = {"value": value, "updated_at": now()}
        self._save()
        self.event("continuity_updated", {"key": key})
        return self.continuity[key]

    def get_continuity(self, key: str) -> str:
        misses = {
            "project_state": PROJECT_MISS,
            "next_step": NEXT_STEP_MISS,
            "blocker": BLOCKER_MISS,
            "checkpoint": CHECKPOINT_MISS,
        }
        return self.continuity.get(key, {}).get("value") or misses[key]

    def handoff(self) -> str:
        return "\n".join(
            [
                "XV9 handoff note",
                f"Current project: {self.get_continuity('project_state')}",
                "Purpose: local daily operating assistant for Otis Duncan.",
                f"Active work: {self.get_continuity('project_state')}",
                f"Next step: {self.get_continuity('next_step')}",
                f"Blockers: {self.get_continuity('blocker')}",
                "Decisions: FastAPI + React/Vite + local Ollama with honest degraded mode.",
                f"Validation state: {self.get_continuity('checkpoint')}",
                "GitHub/repo state: X9 repo configured as https://github.com/otiseduncan/X9; mutations require approval.",
            ]
        )

    def knowledge_files(self) -> list[str]:
        return sorted(path.name for path in KNOWLEDGE.glob("*.md"))


def now() -> str:
    return datetime.now(timezone.utc).isoformat()
