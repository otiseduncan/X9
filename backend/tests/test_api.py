from __future__ import annotations

import os

from fastapi.testclient import TestClient

os.environ["X9_TEST_MODE"] = "1"

from app.main import app  # noqa: E402

client = TestClient(app)


def chat(message: str) -> dict:
    return client.post("/api/chat", json={"message": message}).json()


def test_health_and_model_status():
    assert client.get("/api/health").json()["name"] == "XV9"
    status = client.get("/api/models/status").json()
    assert status["default_model"] == "qwen3:8b"
    assert "qwen3-coder:30b" in status["blocked_models"]


def test_deterministic_identity_and_owner():
    assert chat("what's your name")["response"] == "XV9"
    assert chat("what's my name")["response"] == "Your name is Otis Duncan."


def test_memory_workflow_and_secret_blocking():
    assert chat("remember that I prefer direct answers")["response"] == "Saved."
    remembered = chat("what do you remember about how I like answers")["response"]
    assert "direct answers" in remembered
    assert chat("forget that I prefer direct answers")["response"] == "Forgot."
    assert chat("what do you remember about how I like answers")["response"] == "I don’t have a saved memory for that yet."
    blocked = client.post("/api/brain/remember", json={"text": "api_key=secretvalue"}).json()
    assert blocked["status"] == "blocked"


def test_continuity_and_handoff():
    assert "saved" in chat("we are working on XV9 daily assistant cutover")["response"].lower()
    assert "saved" in chat("the next step is validate typed and voice chat")["response"].lower()
    assert "saved" in chat("the blocker is no blocker right now")["response"].lower()
    assert "XV9 daily assistant cutover" in chat("what are we currently working on")["response"]
    assert "validate typed and voice chat" in chat("what is the next step")["response"]
    assert "no blocker right now" in chat("what is blocked")["response"]
    handoff = chat("create a handoff note")["response"]
    assert "XV9 handoff note" in handoff
    assert "GitHub/repo state" in handoff


def test_file_preview_requires_approval_and_apply_works(tmp_path):
    preview = client.post("/api/files/write-preview", json={"path": "runtime/self_build_smoke/api_test_note.md", "content": "ok"}).json()
    assert preview["status"] == "pending"
    applied = client.post("/api/files/apply", json={"approval_id": preview["id"]}).json()
    assert applied["status"] == "applied"
    duplicate = client.post("/api/files/apply", json={"approval_id": preview["id"]}).json()
    assert duplicate["status"] == "blocked"


def test_github_and_self_build_guards():
    assert client.get("/api/github/status").json()["repo"].endswith("/X9")
    push = client.post("/api/github/push-preview").json()
    assert push["external_mutation"] is True
    blocked = client.post("/api/github/push", json={"approval_id": push["id"]}).json()
    assert blocked["status"] == "blocked"

    proposal = client.post("/api/self-build/propose", json={"goal": "add timestamped validation note"}).json()
    assert proposal["local_mutation"] is True
    applied = client.post("/api/self-build/apply", json={"approval_id": proposal["id"]}).json()
    assert applied["status"] == "applied"
    duplicate = client.post("/api/self-build/apply", json={"approval_id": proposal["id"]}).json()
    assert duplicate["status"] == "blocked"


def test_assets_route_present_or_honest_missing():
    response = client.get("/assets/xoduz-idle.mp4")
    assert response.status_code == 200
