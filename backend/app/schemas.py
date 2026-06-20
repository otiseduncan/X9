from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    voice: bool = False


class ChatResponse(BaseModel):
    response: str
    route: str
    avatar_state: Literal["idle", "listening", "thinking", "speaking", "error"] = "idle"
    receipts: list[dict[str, Any]] = Field(default_factory=list)
    approval: dict[str, Any] | None = None


class MemoryRequest(BaseModel):
    text: str


class RetrieveRequest(BaseModel):
    query: str


class ForgetRequest(BaseModel):
    query: str


class ContinuityUpdate(BaseModel):
    value: str


class FileInspectRequest(BaseModel):
    path: str


class WritePreviewRequest(BaseModel):
    path: str
    content: str


class ApplyRequest(BaseModel):
    approval_id: str


class SelfBuildProposalRequest(BaseModel):
    goal: str


class SelfBuildApplyRequest(BaseModel):
    approval_id: str
