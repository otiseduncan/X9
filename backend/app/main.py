from __future__ import annotations

from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import files, github_tools, self_build
from .brain import BrainStore
from .config import ROOT, ensure_runtime
from .models import model_status
from .router import handle_chat
from .schemas import (
    ApplyRequest,
    ChatRequest,
    ContinuityUpdate,
    FileInspectRequest,
    ForgetRequest,
    MemoryRequest,
    RetrieveRequest,
    SelfBuildApplyRequest,
    SelfBuildProposalRequest,
    WritePreviewRequest,
)

ensure_runtime()
app = FastAPI(title="XV9 Local Assistant API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "name": "XV9", "root": str(ROOT)}


@app.get("/api/system/status")
def system_status():
    return {"root": str(ROOT), "write_boundary": "X:\\", "docker": "unknown", "honest_degraded_mode": True}


@app.get("/api/models/status")
async def models_status(probe: bool = False):
    return await model_status(probe)


@app.post("/api/chat")
async def chat(request: ChatRequest):
    return await handle_chat(request.message, request.voice)


@app.post("/api/files/inspect")
def file_inspect(request: FileInspectRequest):
    return files.inspect_file(request.path)


@app.post("/api/files/write-preview")
def file_write_preview(request: WritePreviewRequest):
    return files.write_preview(request.path, request.content)


@app.post("/api/files/apply")
def file_apply(request: ApplyRequest):
    return files.apply_write(request.approval_id)


@app.post("/api/files/upload")
async def file_upload(file: UploadFile):
    data = await file.read()
    return {"filename": file.filename, "size": len(data), "stored": False, "note": "Upload inspected in-memory only."}


@app.get("/assets/{name}")
def asset(name: str):
    path = ROOT / name
    if name not in {"xoduz-idle.mp4", "xoduz-thinking.mp4", "xoduz-speaking.mp4"} or not path.exists():
        return {"missing": name}
    return FileResponse(path)


@app.get("/api/brain/status")
def brain_status():
    brain = BrainStore()
    return {"identity": "XV9", "owner": "Otis Duncan", "knowledge_files": brain.knowledge_files(), "memory_count": len(brain.memories)}


@app.post("/api/brain/remember")
def remember(request: MemoryRequest):
    return BrainStore().remember(request.text)


@app.post("/api/brain/retrieve")
def retrieve(request: RetrieveRequest):
    return {"answer": BrainStore().retrieve(request.query)}


@app.post("/api/brain/forget")
def forget(request: ForgetRequest):
    return BrainStore().forget(request.query)


@app.get("/api/brain/memories")
def memories():
    brain = BrainStore()
    return {"memories": [m for m in brain.memories if m.get("status") == "approved"]}


@app.get("/api/brain/candidates")
def candidates():
    brain = BrainStore()
    return {"candidates": [m for m in brain.memories if m.get("status") == "pending"]}


@app.get("/api/brain/events")
def events():
    path = ROOT / "runtime" / "brain_events.jsonl"
    if not path.exists():
        return {"events": []}
    return {"events": path.read_text(encoding="utf-8").splitlines()[-100:]}


@app.post("/api/brain/reindex")
def reindex():
    return {"status": "ok", "mode": "keyword_fallback", "semantic": "unavailable unless Ollama embeddings are reachable"}


@app.get("/api/brain/embedding-status")
def embedding_status():
    return {"available": False, "fallback": "keyword", "honest": True}


@app.get("/api/continuity/status")
def continuity_status():
    brain = BrainStore()
    return {
        "project_state": brain.get_continuity("project_state"),
        "next_step": brain.get_continuity("next_step"),
        "blocker": brain.get_continuity("blocker"),
        "checkpoint": brain.get_continuity("checkpoint"),
    }


@app.post("/api/continuity/project-state")
def set_project_state(request: ContinuityUpdate):
    return BrainStore().set_continuity("project_state", request.value)


@app.post("/api/continuity/next-step")
def set_next_step(request: ContinuityUpdate):
    return BrainStore().set_continuity("next_step", request.value)


@app.post("/api/continuity/blocker")
def set_blocker(request: ContinuityUpdate):
    return BrainStore().set_continuity("blocker", request.value)


@app.post("/api/continuity/checkpoint")
def set_checkpoint(request: ContinuityUpdate):
    return BrainStore().set_continuity("checkpoint", request.value)


@app.post("/api/continuity/handoff")
def handoff():
    return {"handoff": BrainStore().handoff()}


@app.get("/api/github/status")
def github_status():
    return github_tools.status()


@app.post("/api/github/push-preview")
def github_push_preview():
    return github_tools.push_preview()


@app.post("/api/github/push")
def github_push(request: ApplyRequest):
    return {"status": "blocked", "reason": "No unapproved push execution is implemented in this local scaffold.", "approval_id": request.approval_id}


@app.post("/api/github/pull-preview")
def github_pull_preview():
    return github_tools.pull_preview()


@app.post("/api/github/pull")
def github_pull(request: ApplyRequest):
    return {"status": "blocked", "reason": "Pull execution requires a hardened executor; preview is implemented.", "approval_id": request.approval_id}


@app.post("/api/self-build/propose")
def self_build_propose(request: SelfBuildProposalRequest):
    return self_build.propose(request.goal)


@app.post("/api/self-build/apply")
def self_build_apply(request: SelfBuildApplyRequest):
    return self_build.apply(request.approval_id)


@app.get("/api/self-build/status")
def self_build_status():
    return self_build.status()
