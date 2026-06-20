from __future__ import annotations

import re

from .brain import BrainStore, MEMORY_MISS
from .github_tools import status as github_status
from .models import chat_with_model
from .schemas import ChatResponse
from .self_build import propose as propose_self_build


async def handle_chat(message: str, voice: bool = False) -> ChatResponse:
    brain = BrainStore()
    raw = message.strip()
    lower = raw.lower()

    if not raw:
        return ChatResponse(response="Say or type something and XV9 will help.", route="empty")

    if "self-build" in lower or "self build" in lower or "proposal" in lower and "build" in lower:
        approval = propose_self_build(raw)
        return ChatResponse(
            response="I created a self-build proposal. It will not mutate files until you approve it in the UI.",
            route="self_build_proposal",
            avatar_state="idle",
            approval=approval,
        )

    if lower in {"what's your name", "what is your name", "your name"}:
        return ChatResponse(response="XV9", route="identity")
    if lower in {"what's my name", "what is my name", "my name"}:
        return ChatResponse(response="Your name is Otis Duncan.", route="owner_identity")
    if "what are we currently working on" in lower:
        return ChatResponse(response=brain.get_continuity("project_state"), route="continuity_project")
    if "what is the next step" in lower:
        return ChatResponse(response=brain.get_continuity("next_step"), route="continuity_next_step")
    if "what is blocked" in lower:
        return ChatResponse(response=brain.get_continuity("blocker"), route="continuity_blocker")
    if "what did we validate last" in lower:
        return ChatResponse(response=brain.get_continuity("checkpoint"), route="continuity_checkpoint")
    if "create a handoff note" in lower:
        return ChatResponse(response=brain.handoff(), route="handoff")
    if lower.startswith("remember that "):
        memory = brain.remember(raw.removeprefix("remember that ").strip())
        if memory.get("status") == "blocked":
            return ChatResponse(response="I blocked that memory because it looked like a secret.", route="memory_blocked")
        if memory.get("status") == "pending":
            return ChatResponse(response="I staged that memory for approval before it can be retrieved.", route="memory_pending")
        return ChatResponse(response="Saved.", route="memory_saved")
    if lower.startswith("what do you remember"):
        return ChatResponse(response=brain.retrieve(raw), route="memory_retrieve")
    if lower.startswith("forget that "):
        result = brain.forget(raw.removeprefix("forget that ").strip())
        return ChatResponse(response="Forgot." if result["deleted"] else MEMORY_MISS, route="memory_forget")
    if lower.startswith("we are working on "):
        value = raw[len("we are working on ") :]
        brain.set_continuity("project_state", value)
        return ChatResponse(response=f"Current project state saved: {value}", route="continuity_set_project")
    if lower.startswith("the next step is "):
        value = raw[len("the next step is ") :]
        brain.set_continuity("next_step", value)
        return ChatResponse(response=f"Next step saved: {value}", route="continuity_set_next")
    if lower.startswith("the blocker is "):
        value = raw[len("the blocker is ") :]
        brain.set_continuity("blocker", value)
        return ChatResponse(response=f"Blocker saved: {value}", route="continuity_set_blocker")
    if lower.startswith("validated ") or lower.startswith("the validation checkpoint is "):
        value = re.sub(r"^(validated|the validation checkpoint is)\s*", "", raw, flags=re.I)
        brain.set_continuity("checkpoint", value)
        return ChatResponse(response=f"Validation checkpoint saved: {value}", route="continuity_set_checkpoint")
    if "check github status" in lower:
        return ChatResponse(response="GitHub status checked. See receipt.", route="github_status", receipts=[github_status()])

    text, receipt = await chat_with_model(raw)
    return ChatResponse(response=text, route="model_chat", avatar_state="speaking" if voice else "idle", receipts=[receipt])
