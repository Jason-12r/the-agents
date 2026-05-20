from fastapi import FastAPI
from browser.browser import OpenClawBrowser, OpenClawGateway

app = FastAPI(title="OpenClaw Gateway")
browser = OpenClawBrowser(screenshot_dir="/app/screenshots")
gateway = OpenClawGateway(browser)


@app.post("/execute")
async def execute(payload: dict):
    task = payload.get("task", "")
    params = payload.get("params", {})
    return await gateway.execute(task, params)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "openclaw"}