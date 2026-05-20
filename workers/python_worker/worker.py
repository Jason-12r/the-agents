from __future__ import annotations

import asyncio
import json
import os
import time
import traceback
from pathlib import Path
from typing import Any, Dict, Optional


class PythonWorker:
    REQUIRED_LIBS = ["numpy", "scipy", "pandas", "matplotlib"]

    def __init__(self, workspace_dir: Optional[str] = None):
        root = Path(os.getenv("AI_SYSTEM_ROOT", r"D:\mysoftware\thedouyin\deploy-stack"))
        self._workspace = Path(workspace_dir) if workspace_dir else root / "state" / "workers" / "python" / "workspace"
        self._workspace.mkdir(parents=True, exist_ok=True)

    def check_environment(self) -> Dict[str, Any]:
        missing = []
        installed = []
        for lib in self.REQUIRED_LIBS:
            try:
                __import__(lib)
                installed.append(lib)
            except ImportError:
                missing.append(lib)
        return {
            "installed": installed,
            "missing": missing,
            "ready": len(missing) == 0,
        }

    async def ensure_environment(self) -> Dict[str, Any]:
        env = self.check_environment()
        if env["ready"]:
            return {"status": "ready", "installed": env["installed"], "message": "所有科学计算库已就绪"}
        results = []
        for lib in env["missing"]:
            result = await self.install_package(lib)
            results.append({"library": lib, "status": result["status"], "stderr": result.get("stderr", "")[:200]})
        env2 = self.check_environment()
        return {
            "status": "ready" if env2["ready"] else "partial",
            "installed": env2["installed"],
            "missing": env2["missing"],
            "install_results": results,
            "message": f"已安装 {sum(1 for r in results if r['status']=='success')}/{len(results)} 个缺失库" if results else "无需安装",
        }

    async def execute(self, code: str, timeout: int = 60) -> Dict[str, Any]:
        result = {
            "status": "pending",
            "stdout": "",
            "stderr": "",
            "error": None,
            "execution_time": 0,
            "artifacts": [],
        }

        tmpfile = self._workspace / f"exec_{int(time.time())}.py"
        try:
            tmpfile.write_text(code, encoding="utf-8")
            start = time.time()
            proc = await asyncio.create_subprocess_exec(
                "python",
                str(tmpfile),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            try:
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
                result["stdout"] = stdout.decode("utf-8", errors="replace")
                result["stderr"] = stderr.decode("utf-8", errors="replace")
                result["status"] = "success" if proc.returncode == 0 else "failed"
                result["exit_code"] = proc.returncode
            except asyncio.TimeoutError:
                proc.kill()
                result["status"] = "timeout"
                result["error"] = f"执行超时 ({timeout}s)"

            result["execution_time"] = time.time() - start
            out_path = self._workspace / f"exec_{int(time.time())}.stdout.txt"
            out_path.write_text(result["stdout"], encoding="utf-8")
            result["artifacts"].append({"kind": "stdout", "name": "python_stdout", "path": str(out_path)})

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            result["traceback"] = traceback.format_exc()
        finally:
            try:
                tmpfile.unlink(missing_ok=True)
            except Exception:
                pass

        return result

    async def run_experiment(self, code: str, params: Dict[str, Any], iterations: int = 1) -> Dict[str, Any]:
        results = []
        for i in range(iterations):
            full_code = f"""
# Experiment iteration {i + 1}
params = {json.dumps(params, ensure_ascii=False)}
iteration = {i + 1}

{code}
"""
            result = await self.execute(full_code)
            results.append(result)

        return {
            "status": "completed",
            "iterations": iterations,
            "results": results,
            "summary": {
                "success_count": sum(1 for r in results if r["status"] == "success"),
                "failed_count": sum(1 for r in results if r["status"] != "success"),
            },
        }

    async def install_package(self, package_name: str) -> Dict[str, Any]:
        proc = await asyncio.create_subprocess_exec(
            "pip",
            "install",
            package_name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        return {
            "status": "success" if proc.returncode == 0 else "failed",
            "stdout": stdout.decode("utf-8", errors="replace"),
            "stderr": stderr.decode("utf-8", errors="replace"),
        }