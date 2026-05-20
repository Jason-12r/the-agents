from fastapi import FastAPI
from worker import PythonWorker

app = FastAPI(title="Python Worker")
worker = PythonWorker(workspace_dir="/app/workspace")


@app.post("/execute")
async def execute(payload: dict):
    code = payload.get("code", "")
    timeout = payload.get("timeout", 60)
    return await worker.execute(code, timeout)


@app.post("/experiment")
async def experiment(payload: dict):
    code = payload.get("code", "")
    params = payload.get("params", {})
    iterations = payload.get("iterations", 1)
    return await worker.run_experiment(code, params, iterations)


@app.post("/install")
async def install(payload: dict):
    package = payload.get("package", "")
    return await worker.install_package(package)


@app.get("/health")
async def health():
    env = worker.check_environment()
    return {"status": "ok", "service": "python-worker", "environment": env}