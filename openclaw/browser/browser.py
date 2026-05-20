from __future__ import annotations

import aiohttp
import asyncio
import json
import os
import random
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


class OpenClawBrowser:
    def __init__(self, headless: bool = True, screenshot_dir: str = "openclaw/screenshots"):
        root = Path(os.getenv("AI_SYSTEM_ROOT", r"D:\mysoftware\thedouyin\deploy-stack"))
        self._headless = headless
        self._root = root
        self._screenshot_dir = Path(screenshot_dir)
        if not self._screenshot_dir.is_absolute():
            self._screenshot_dir = root / "state" / "openclaw" / "screenshots"
        self._download_dir = root / "state" / "downloads" / "openclaw"
        self._log_dir = root / "logs" / "openclaw"
        for directory in [self._screenshot_dir, self._download_dir, self._log_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        self._session: Optional[aiohttp.ClientSession] = None
        self._user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        ]

    async def _ensure_session(self):
        if self._session is None:
            self._session = aiohttp.ClientSession()

    async def close(self):
        if self._session:
            await self._session.close()
            self._session = None

    def _headers(self) -> Dict[str, str]:
        return {"User-Agent": random.choice(self._user_agents), "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}

    def _log(self, task_name: str, payload: Dict[str, Any]) -> str:
        path = self._log_dir / f"{int(time.time())}_{task_name}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return str(path)

    async def search_and_extract(
        self,
        query: str,
        target_url: Optional[str] = None,
        extract_fields: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        await self._ensure_session()
        result = {"query": query, "target_url": target_url, "timestamp": time.time(), "data": [], "screenshots": [], "logs": []}
        try:
            search_url = target_url or f"https://www.google.com/search?q={query}"
            async with self._session.get(search_url, headers=self._headers(), timeout=aiohttp.ClientTimeout(total=30)) as response:
                result["status_code"] = response.status
                html = await response.text()
                result["html_snapshot"] = self._save_text_snapshot(query or "search", html)
                if response.status == 200:
                    result["data"] = self._parse_html(html, extract_fields or [])
                    result["status"] = "success"
                else:
                    result["status"] = "failed"
                    result["error"] = f"HTTP {response.status}"
        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
        result["log_path"] = self._log("search", result)
        return result

    def _save_text_snapshot(self, name: str, content: str) -> str:
        path = self._log_dir / f"{int(time.time())}_{name}.html"
        path.write_text(content, encoding="utf-8", errors="ignore")
        return str(path)

    def _parse_html(self, html: str, fields: List[str]) -> List[Dict[str, Any]]:
        import re
        results = []
        title_match = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
        if title_match:
            results.append({"field": "title", "value": title_match.group(1).strip()})
        meta_match = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
        if meta_match:
            results.append({"field": "description", "value": meta_match.group(1).strip()})
        text_matches = re.findall(r">([^<]{20,})<", html)
        for i, text in enumerate(text_matches[:20]):
            clean_text = text.strip()
            if clean_text:
                results.append({"field": f"text_{i}", "value": clean_text})
        return results

    async def extract_product_data(self, platform: str, keyword: str, max_items: int = 50) -> Dict[str, Any]:
        await self._ensure_session()
        result = {"platform": platform, "keyword": keyword, "timestamp": time.time(), "products": [], "total_count": 0, "logs": []}
        search_urls = {
            "pinduoduo": f"https://mobile.yangkeduo.com/search_result.html?search_key={keyword}",
            "taobao": f"https://s.taobao.com/search?q={keyword}",
            "jd": f"https://search.jd.com/Search?keyword={keyword}",
        }
        url = search_urls.get(platform, search_urls["pinduoduo"])
        try:
            async with self._session.get(url, headers=self._headers(), timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status == 200:
                    html = await response.text()
                    snapshot = self._save_text_snapshot(f"{platform}_{keyword}", html)
                    products = self._extract_products(html, platform)
                    result["products"] = products[:max_items]
                    result["total_count"] = len(products)
                    result["status"] = "success"
                    result["html_snapshot"] = snapshot
                else:
                    result["status"] = "failed"
                    result["error"] = f"HTTP {response.status}"
        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
        result["log_path"] = self._log("extract_products", result)
        return result

    def _extract_products(self, html: str, platform: str) -> List[Dict[str, Any]]:
        import re
        products = []
        price_pattern = re.compile(r"(?:价格|price)[\s:：]*([\d.]+)", re.IGNORECASE)
        name_pattern = re.compile(r'(?:title|alt|name)["\']\s*[=>]\s*["\']([^"\']{4,80})["\']', re.IGNORECASE)
        names = name_pattern.findall(html)
        prices = price_pattern.findall(html)
        for i in range(min(len(names), len(prices), 50)):
            products.append({"name": names[i].strip(), "price": float(prices[i]), "platform": platform, "rank": i + 1})
        return products

    async def take_screenshot(self, url: str, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = f"screenshot_{int(time.time())}.png"
        filepath = self._screenshot_dir / filename
        await self._ensure_session()
        try:
            async with self._session.get(url, headers=self._headers(), timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status == 200:
                    content = await response.read()
                    filepath.write_bytes(content)
                    return str(filepath)
        except Exception:
            pass
        return ""

    async def download_file(self, url: str, save_path: str) -> bool:
        await self._ensure_session()
        try:
            async with self._session.get(url, headers=self._headers(), timeout=aiohttp.ClientTimeout(total=60)) as response:
                if response.status == 200:
                    path = Path(save_path)
                    if not path.is_absolute():
                        path = self._download_dir / save_path
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(await response.read())
                    return True
        except Exception:
            pass
        return False

    async def execute_script(self, script_name: str, params: Dict[str, Any], task_id: Optional[str] = None) -> Dict[str, Any]:
        script_path = Path("openclaw/scripts") / f"{script_name}.json"
        if script_path.exists():
            script = json.loads(script_path.read_text(encoding="utf-8"))
            results = []
            for step in script.get("steps", []):
                action = step.get("action")
                if action == "search":
                    result = await self.search_and_extract(query=params.get("query", ""), target_url=step.get("url"), extract_fields=step.get("fields", []))
                    results.append(result)
                elif action == "extract_products":
                    result = await self.extract_product_data(platform=step.get("platform", "pinduoduo"), keyword=params.get("keyword", ""), max_items=step.get("max_items", 50))
                    results.append(result)
                elif action == "screenshot":
                    filepath = await self.take_screenshot(url=step.get("url", ""), filename=step.get("filename"))
                    results.append({"screenshot": filepath})
            out = {"script": script_name, "results": results, "status": "completed"}
            out["log_path"] = self._log(f"script_{script_name}", out)
            if task_id:
                out["task_id"] = task_id
            return out
        return {"error": f"Script '{script_name}' not found", "status": "failed"}

    def get_paths(self) -> Dict[str, str]:
        return {
            "screenshots": str(self._screenshot_dir),
            "downloads": str(self._download_dir),
            "logs": str(self._log_dir),
        }


class OpenClawGateway:
    def __init__(self, browser: OpenClawBrowser):
        self._browser = browser

    async def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        params = params or {}
        task_id = params.get("task_id")
        if "搜索" in task or "search" in task.lower():
            return await self._browser.search_and_extract(query=params.get("query", task), target_url=params.get("url"), extract_fields=params.get("fields", ["title", "description"]))
        if "商品" in task or "product" in task.lower():
            return await self._browser.extract_product_data(platform=params.get("platform", "pinduoduo"), keyword=params.get("keyword", task), max_items=params.get("max_items", 50))
        if "截图" in task or "screenshot" in task.lower():
            filepath = await self._browser.take_screenshot(url=params.get("url", ""), filename=params.get("filename"))
            return {"screenshot": filepath, "status": "completed", "task_id": task_id}
        if "脚本" in task or "script" in task.lower():
            return await self._browser.execute_script(script_name=params.get("script_name", "default"), params=params, task_id=task_id)
        return await self._browser.search_and_extract(query=task)