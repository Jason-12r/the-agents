from __future__ import annotations

import logging
import os
from typing import Any

from fastapi import FastAPI, HTTPException
from openai import AsyncOpenAI

logger = logging.getLogger("ollama-proxy")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

app = FastAPI(title="Ollama Proxy", version="0.1.0")

router_base_url = os.getenv("AIROUTER_BASE_URL", "https://api.deepseek.com/v1")
router_api_key = os.getenv("AIROUTER_API_KEY", "")
default_model = os.getenv("OLLAMA_MODEL", "deepseek-v4-pro")
client = AsyncOpenAI(api_key=router_api_key, base_url=router_base_url)
logger.info("Ollama proxy initialized | provider=deepseek | base_url=%s | model=%s", router_base_url, default_model)


def _normalize_messages(payload: dict[str, Any]) -> list[dict[str, Any]]:
    messages = payload.get("messages")
    if messages:
        return list(messages)
    prompt = payload.get("prompt", "")
    if prompt:
        return [{"role": "user", "content": prompt}]
    return []


async def _chat_completion(payload: dict[str, Any]) -> Any:
    if not router_api_key:
        raise HTTPException(status_code=500, detail="AIROUTER_API_KEY is not configured")

    model = payload.get("model") or default_model
    completion = await client.chat.completions.create(
        model=model,
        messages=_normalize_messages(payload),
        temperature=payload.get("temperature", 0.2),
        top_p=payload.get("top_p", 1.0),
        max_tokens=payload.get("max_tokens", 4096),
        stream=False,
    )
    return completion.model_dump()


async def _embedding(payload: dict[str, Any]) -> Any:
    if not router_api_key:
        raise HTTPException(status_code=500, detail="AIROUTER_API_KEY is not configured")

    model = payload.get("model") or default_model
    input_text = payload.get("input")
    if input_text is None:
        raise HTTPException(status_code=400, detail="input is required")

    embedding = await client.embeddings.create(
        model=model,
        input=input_text,
    )
    return embedding.model_dump()


def _model_details() -> dict[str, Any]:
    return {
        "name": default_model,
        "model": default_model,
        "modified_at": "2026-05-12T00:00:00Z",
        "size": 0,
        "digest": "proxy",
        "details": {
            "parent_model": "",
            "format": "proxy",
            "family": "proxy",
            "families": ["proxy"],
            "parameter_size": "proxy",
            "quantization_level": "proxy",
        },
    }


@app.get("/")
async def root() -> dict[str, str]:
    return {"status": "ok", "service": "ollama-proxy"}


@app.get("/api/version")
async def version() -> dict[str, str]:
    return {"version": "0.1.0"}


@app.get("/api/tags")
async def tags() -> dict[str, Any]:
    return {
        "models": [
            _model_details()
        ]
    }


@app.get("/api/show")
async def show(model: str | None = None) -> dict[str, Any]:
    details = _model_details()
    if model and model != default_model:
        details = {**details, "name": model, "model": model}
    return {
        **details,
        "license": "proxy",
        "modelfile": "FROM proxy",
        "parameters": "",
        "template": "",
    }


@app.post("/api/pull")
async def pull(payload: dict[str, Any]) -> dict[str, Any]:
    model = payload.get("name") or payload.get("model") or default_model
    return {
        "status": "success",
        "digest": "proxy",
        "total": 0,
        "completed": 0,
        "model": model,
    }


@app.post("/api/chat")
async def ollama_chat(payload: dict[str, Any]) -> Any:
    return await _chat_completion(payload)


@app.post("/api/generate")
async def ollama_generate(payload: dict[str, Any]) -> Any:
    return await _chat_completion(payload)


@app.post("/api/embeddings")
async def ollama_embeddings(payload: dict[str, Any]) -> Any:
    return await _embedding(payload)


@app.get("/v1/models")
async def models() -> dict[str, Any]:
    return {
        "object": "list",
        "data": [
            {
                "id": default_model,
                "object": "model",
                "owned_by": "ollama-proxy",
            }
        ],
    }


@app.post("/v1/chat/completions")
async def chat_completions(payload: dict[str, Any]) -> Any:
    return await _chat_completion(payload)


@app.post("/v1/responses")
async def responses(payload: dict[str, Any]) -> Any:
    return await _chat_completion(payload)


@app.post("/v1/embeddings")
async def v1_embeddings(payload: dict[str, Any]) -> Any:
    return await _embedding(payload)