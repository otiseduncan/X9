from __future__ import annotations

import httpx

from .config import BLOCKED_MODELS, DEFAULT_MODEL, EMBEDDING_MODEL, FALLBACK_MODEL, OLLAMA_BASE_URL, REASONING_MODEL


async def model_status(probe: bool = False) -> dict:
    base = {
        "provider": "ollama",
        "base_url": OLLAMA_BASE_URL,
        "default_model": DEFAULT_MODEL,
        "reasoning_model": REASONING_MODEL,
        "fallback_model": FALLBACK_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "blocked_models": sorted(BLOCKED_MODELS),
        "available": False,
        "probe": probe,
    }
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            response.raise_for_status()
            names = [m.get("name") for m in response.json().get("models", [])]
            base["available"] = True
            base["installed_models"] = names
            if probe:
                generation = await client.post(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    json={"model": DEFAULT_MODEL, "prompt": "Reply with XV9 OK.", "stream": False},
                    timeout=20,
                )
                generation.raise_for_status()
                base["probe_response"] = generation.json().get("response", "").strip()
    except Exception as exc:  # noqa: BLE001 - public status must be honest, not explosive.
        base["available"] = False
        base["error"] = str(exc)
    return base


async def chat_with_model(message: str) -> tuple[str, dict]:
    status = await model_status(False)
    if not status.get("available"):
        return (
            "Local model is unavailable right now, so XV9 is answering from deterministic local fallback instead.",
            {"model_available": False, "model": DEFAULT_MODEL},
        )
    try:
        async with httpx.AsyncClient(timeout=35) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": DEFAULT_MODEL,
                    "prompt": f"You are XV9, Otis Duncan's local assistant. Answer directly.\nUser: {message}",
                    "stream": False,
                },
            )
            response.raise_for_status()
            return response.json().get("response", "").strip(), {"model_available": True, "model": DEFAULT_MODEL}
    except Exception as exc:  # noqa: BLE001
        return (
            "Local model generation failed, so XV9 is using deterministic fallback for this turn.",
            {"model_available": False, "model": DEFAULT_MODEL, "error": str(exc)},
        )
