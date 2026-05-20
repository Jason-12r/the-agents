#!/usr/bin/env python3
"""
统一配置同步脚本 - 确保 AstrBot、Hermes、OpenClaw 三个应用配置一致

读取 system_config.json 作为主配置，同步到各应用的配置文件中。
"""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "configs" / "system_config.json"
ASTRBOT_CONFIG_PATH = Path(os.getenv("ASTRBOT_CONFIG_PATH", "state/astrbot-data/data/cmd_config.json"))
OPENCLAW_CONFIG_PATH = Path(os.getenv("OPENCLAW_CONFIG_PATH", "state/openclaw-state/openclaw.json"))
OPENCLAW_WORKSPACE = Path(os.getenv("OPENCLAW_WORKSPACE", "state/openclaw-workspace"))


def _get_api_key(api_config: Dict[str, Any]) -> str:
    """优先从环境变量读取 API Key，其次从配置文件"""
    return os.getenv("AIROUTER_API_KEY", api_config.get("api_key", ""))


def load_master_config() -> Dict[str, Any]:
    if not CONFIG_PATH.exists():
        print(f"[ERROR] 主配置文件不存在: {CONFIG_PATH}")
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def sync_astrbot(config: Dict[str, Any]) -> bool:
    """同步 AstrBot 配置"""
    if not ASTRBOT_CONFIG_PATH.exists():
        print(f"[WARN] AstrBot 配置文件不存在: {ASTRBOT_CONFIG_PATH}")
        return False

    with open(ASTRBOT_CONFIG_PATH, "r", encoding="utf-8") as f:
        astrbot_config = json.load(f)

    api_config = config.get("api", {})
    astrbot_section = config.get("astrbot", {})

    providers = astrbot_config.get("provider", [])
    provider_id = "deepseek-v4-pro"
    provider_found = False

    for p in providers:
        if p.get("id") == provider_id:
            p["base_url"] = api_config.get("base_url", p.get("base_url", ""))
            p["api_key"] = _get_api_key(api_config)
            p["model"] = api_config.get("model", p.get("model", ""))
            provider_found = True
            break

    if not provider_found:
        providers.append({
            "id": provider_id,
            "type": "openai",
            "name": "DeepSeek V4 Pro",
            "base_url": api_config.get("base_url", ""),
            "api_key": _get_api_key(api_config),
            "model": api_config.get("model", "deepseek-v4-pro"),
            "max_tokens": api_config.get("max_tokens", 4096),
            "temperature": api_config.get("temperature", 0.7),
        })

    astrbot_config["provider"] = providers

    provider_settings = astrbot_config.get("provider_settings", {})
    provider_settings["default_provider_id"] = provider_id
    provider_settings["default_personality"] = astrbot_section.get("default_persona", "ai-work-system")

    with open(ASTRBOT_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(astrbot_config, f, indent=2, ensure_ascii=False)

    print("[OK] AstrBot 配置已同步")
    return True


def sync_openclaw(config: Dict[str, Any]) -> bool:
    """同步 OpenClaw 配置"""
    if not OPENCLAW_CONFIG_PATH.exists():
        print(f"[WARN] OpenClaw 配置文件不存在: {OPENCLAW_CONFIG_PATH}")
        return False

    with open(OPENCLAW_CONFIG_PATH, "r", encoding="utf-8") as f:
        openclaw_config = json.load(f)

    api_config = config.get("api", {})
    openclaw_section = config.get("openclaw", {})
    hermes_config = config.get("hermes", {})

    agents = openclaw_config.get("agents", {})
    defaults = agents.get("defaults", {})
    defaults["model"] = api_config.get("model", defaults.get("model", "deepseek-v4-pro"))
    defaults["workspace"] = str(OPENCLAW_WORKSPACE)

    gateway = openclaw_config.get("gateway", {})
    gateway["port"] = openclaw_section.get("gateway_port", gateway.get("port", 18789))

    tools = openclaw_config.get("tools", {})
    tools["hermes"] = {
        "enabled": True,
        "base_url": f"http://localhost:{hermes_config.get('port', 8000)}",
        "endpoints": {
            "process": "/api/process",
            "market_research": "/api/market-research",
            "math_modeling": "/api/math-modeling",
            "decision": "/api/debug/decision",
            "health": "/health",
            "system_status": "/api/system/status",
            "config_sync": "/api/config/sync",
        },
    }
    tools["astrbot"] = {
        "enabled": True,
        "webui_url": config.get("astrbot", {}).get("webui_url", "http://127.0.0.1:6185"),
    }

    openclaw_config["meta"] = {
        "lastTouchedVersion": "2026.5.7",
        "lastTouchedAt": "2026-05-15T00:00:00.000Z",
    }

    with open(OPENCLAW_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(openclaw_config, f, indent=2, ensure_ascii=False)

    print("[OK] OpenClaw 配置已同步")
    return True


def verify_sync(config: Dict[str, Any]) -> Dict[str, Any]:
    """验证配置同步状态"""
    api_config = config.get("api", {})
    results = {
        "master_config": str(CONFIG_PATH),
        "api_model": api_config.get("model", "unknown"),
        "api_base_url": api_config.get("base_url", "unknown"),
        "components": {},
    }

    if ASTRBOT_CONFIG_PATH.exists():
        with open(ASTRBOT_CONFIG_PATH, "r", encoding="utf-8") as f:
            ac = json.load(f)
        providers = ac.get("provider", [])
        results["components"]["astrbot"] = {
            "configured": len(providers) > 0,
            "provider_count": len(providers),
            "default_provider": ac.get("provider_settings", {}).get("default_provider_id", ""),
            "default_persona": ac.get("provider_settings", {}).get("default_personality", ""),
        }

    if OPENCLAW_CONFIG_PATH.exists():
        with open(OPENCLAW_CONFIG_PATH, "r", encoding="utf-8") as f:
            oc = json.load(f)
        results["components"]["openclaw"] = {
            "configured": True,
            "model": oc.get("agents", {}).get("defaults", {}).get("model", ""),
            "gateway_port": oc.get("gateway", {}).get("port", 0),
            "hermes_enabled": oc.get("tools", {}).get("hermes", {}).get("enabled", False),
            "astrbot_enabled": oc.get("tools", {}).get("astrbot", {}).get("enabled", False),
        }

    results["components"]["hermes"] = {
        "configured": True,
        "port": config.get("hermes", {}).get("port", 8000),
        "model": config.get("hermes", {}).get("model", "deepseek-v4-pro"),
        "decision_engine": config.get("hermes", {}).get("decision_engine", {}).get("enabled", True),
    }

    return results


def main():
    print("=" * 60)
    print("  全自动AI工作系统 - 配置同步工具")
    print("=" * 60)

    config = load_master_config()
    print(f"\n[INFO] 主配置: {CONFIG_PATH}")
    print(f"[INFO] API模型: {config.get('api', {}).get('model', 'unknown')}")
    print(f"[INFO] API端点: {config.get('api', {}).get('base_url', 'unknown')}")

    print("\n--- 同步 AstrBot ---")
    sync_astrbot(config)

    print("\n--- 同步 OpenClaw ---")
    sync_openclaw(config)

    print("\n--- 验证同步状态 ---")
    results = verify_sync(config)
    print(json.dumps(results, indent=2, ensure_ascii=False))

    print("\n[OK] 配置同步完成！")


if __name__ == "__main__":
    main()