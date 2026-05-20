from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException

from browser.browser import OpenClawBrowser, OpenClawGateway

app = FastAPI(title="OpenClaw Gateway", version="1.0.0")

browser = OpenClawBrowser(headless=True, screenshot_dir="screenshots")
gateway = OpenClawGateway(browser)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "openclaw-gateway"}


@app.post("/execute")
async def execute(payload: dict[str, Any]) -> Any:
    task = payload.get("task", "")
    params = payload.get("params", {})
    task_id = payload.get("task_id", "")

    if not task:
        raise HTTPException(status_code=400, detail="task parameter is required")

    if task_id:
        params["task_id"] = task_id
    result = await gateway.execute(task, params)
    return result


@app.post("/search")
async def search(payload: dict[str, Any]) -> Any:
    query = payload.get("query", "")
    url = payload.get("url")
    fields = payload.get("fields", ["title", "description"])

    if not query:
        raise HTTPException(status_code=400, detail="query parameter is required")

    return await browser.search_and_extract(query, url, fields)


@app.post("/extract-products")
async def extract_products(payload: dict[str, Any]) -> Any:
    platform = payload.get("platform", "pinduoduo")
    keyword = payload.get("keyword", "")
    max_items = payload.get("max_items", 50)

    if not keyword:
        raise HTTPException(status_code=400, detail="keyword parameter is required")

    return await browser.extract_product_data(platform, keyword, max_items)


@app.post("/screenshot")
async def screenshot(payload: dict[str, Any]) -> Any:
    url = payload.get("url", "")
    filename = payload.get("filename")

    if not url:
        raise HTTPException(status_code=400, detail="url parameter is required")

    filepath = await browser.take_screenshot(url, filename)
    return {"screenshot": filepath, "status": "success" if filepath else "failed"}


@app.post("/script")
async def run_script(payload: dict[str, Any]) -> Any:
    script_name = payload.get("script_name", "")
    params = payload.get("params", {})

    if not script_name:
        raise HTTPException(status_code=400, detail="script_name parameter is required")

    return await browser.execute_script(script_name, params)


@app.post("/crawl")
async def crawl(payload: dict[str, Any]) -> Any:
    url = payload.get("url", "")
    extract_rules = payload.get("extract_rules")

    if not url:
        raise HTTPException(status_code=400, detail="url parameter is required")

    return await browser.search_and_extract(
        query="",
        target_url=url,
        extract_fields=extract_rules.get("fields", []) if extract_rules else [],
    )