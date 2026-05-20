# AI工作流部署栈

## 架构概览

本部署栈实现了一个完整的AI工作流系统：

```
AstrBot (本地裸机) → Hermes (Docker) → MetaGPT (Docker)
                                          ↓
                                  OpenClaw (本地裸机)
                                          ↓
                                中转站API (https://airouter.service.itstudio.club/v1)
```

## 已定位的本机路径

- AstrBot 源码：`D:\hometeach\astrbot\AstrBot`
- MetaGPT 源码：`D:\competition\tools\the whole tools\MetaGPT`
- Ollama 数据：`D:\mysoftware\thedouyin\deploy-stack\state\ollama`
- MetaGPT 配置：`D:\mysoftware\thedouyin\deploy-stack\state\metagpt\config2.yaml`
- OpenClaw 本地安装：`D:\mysoftware\thedouyin\deploy-stack\state\openclaw`
- 主机缓存：`D:\mysoftware\thedouyin\deploy-stack\state\cache`
- Docker CLI 配置：`D:\mysoftware\thedouyin\deploy-stack\state\docker-cli`

## 一键启动

在 PowerShell 里执行：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\start.ps1
```

脚本功能：
1. 自动配置AstrBot的provider source指向Hermes
2. 校正MetaGPT的OpenAI兼容配置（中转站地址和密钥）
3. 启动Docker容器（Ollama、Hermes、MetaGPT）
4. 将缓存目录切换到D盘，避免占用C盘空间

## Docker Compose 部署

### 服务列表

| 服务 | 端口 | 说明 |
|------|------|------|
| Hermes | 8000 | 任务调度核心，接收AstrBot请求 |
| Ollama | 11434 | 兼容层代理，转发到中转站 |
| MetaGPT | 容器内部 | 多智能体分析服务 |

### 网络配置

容器网络：`172.20.0.0/24`

容器可通过 `host.docker.internal` 访问本地服务（如OpenClaw）

## 直接的 Docker run 命令

如果你不想走 `docker compose`，下面是等价的 `docker run` 版本：

```powershell
docker network create ai-stack --subnet=172.20.0.0/24
```

### Ollama 代理

```powershell
docker build `
	-t ollama-proxy:local `
	-f "D:\mysoftware\thedouyin\deploy-stack\ollama\Dockerfile" `
	"D:\mysoftware\thedouyin\deploy-stack\ollama"

docker run -d `
	--name ollama `
	--restart unless-stopped `
	--network ai-stack `
	-p 11434:11434 `
	-e AIROUTER_BASE_URL=https://airouter.service.itstudio.club/v1 `
	-e AIROUTER_API_KEY=YOUR_API_KEY `
	-e OLLAMA_MODEL=gpt-5.5 `
	ollama-proxy:local
```

说明：这里的 Ollama 是兼容层代理，底层转发到中转站，不本地运行模型。

### Hermes 调度器

```powershell
docker build `
	-t hermes:local `
	-f "D:\mysoftware\thedouyin\deploy-stack\hermes\Dockerfile" `
	"D:\mysoftware\thedouyin\deploy-stack\hermes"

docker run -d `
	--name hermes `
	--restart unless-stopped `
	--network ai-stack `
	--add-host host.docker.internal:host-gateway `
	-p 8000:8000 `
	-e AIROUTER_BASE_URL=https://airouter.service.itstudio.club/v1 `
	-e AIROUTER_API_KEY=YOUR_API_KEY `
	-e HERMES_MODEL=gpt-5.5 `
	-e HERMES_SYSTEM_PROMPT='你是Hermes，AstrBot的智能调度层。理解意图、拆解任务、调用工具、汇总报告。' `
	-e META_GPT_URL=http://metagpt:8000 `
	-e OPENCLAW_GATEWAY_URL=http://host.docker.internal:18789 `
	hermes:local
```

### MetaGPT

```powershell
docker build `
	-t metagpt:local `
	-f "D:\competition\tools\the whole tools\MetaGPT\Dockerfile" `
	"D:\competition\tools\the whole tools\MetaGPT"

docker run -d `
	--name metagpt `
	--restart unless-stopped `
	--network ai-stack `
	-e PYTHONUNBUFFERED=1 `
	-v "D:\mysoftware\thedouyin\deploy-stack\state\metagpt:/root/.metagpt" `
	-v "D:\competition\tools\the whole tools\MetaGPT\workspace:/app/metagpt/workspace" `
	metagpt:local
```

说明：MetaGPT 使用 Docker 纯净镜像环境，避免本地 `tree_sitter_python` 等依赖问题。

## OpenClaw 本地安装

OpenClaw 需要在 Windows 本机运行（需操控桌面、浏览器、键鼠）：

```powershell
npm config set cache "D:\mysoftware\thedouyin\deploy-stack\state\cache\npm"
npm config set prefix "D:\mysoftware\thedouyin\deploy-stack\state\npm-global"
npm install -g openclaw@latest
openclaw onboard --install-daemon
openclaw doctor
```

安装完成后，OpenClaw 将在 `http://localhost:18789` 提供服务。

## AstrBot 对接配置

`start.ps1` 会自动配置 AstrBot：
- 创建 provider source 指向 Hermes (`http://localhost:8000/v1`)
- 设置默认模型为 `gpt-5.5`
- AstrBot 保留本地裸机部署，作为唯一对外入口

## 完整工作流测试

启动所有服务后，在 AstrBot 发送以下指令测试完整流程：

```text
帮我调研拼多多防滑瑜伽袜蓝海市场，自动爬取商品、价格、销量、用户差评，分析3个小众市场缺口，生成大学生可落地的选品报告。
```

工作流执行步骤：
1. AstrBot 接收指令 → 转发给 Hermes
2. Hermes 调用中转模型理解意图、拆解任务
3. Hermes 调度 OpenClaw 爬取电商数据
4. 数据流转给 MetaGPT 做多智能体分析
5. 分析结果通过中转模型优化整理
6. 最终报告回流至 AstrBot

## 服务端口汇总

| 服务 | 端口 | 访问地址 |
|------|------|----------|
| AstrBot WebUI | 6185 | http://localhost:6185 |
| Hermes API | 8000 | http://localhost:8000 |
| Ollama API | 11434 | http://localhost:11434 |
| OpenClaw | 18789 | http://localhost:18789 |

## 运行顺序

1. 启动 Docker Desktop
2. 运行 `.\start.ps1` 启动容器
3. 安装 OpenClaw：`npm install -g openclaw@latest && openclaw onboard --install-daemon`
4. 在 AstrBot 发送测试指令

## 日志查看

```powershell
docker compose logs -f hermes
docker compose logs -f ollama
docker compose logs -f metagpt
```

## 排错指南

### 端口冲突
检查端口占用：
```powershell
netstat -ano | findstr ":8000"
netstat -ano | findstr ":11434"
```

### 容器网络问题
```powershell
docker network inspect ai-stack
docker exec hermes ping host.docker.internal
```

### Hermes 健康检查
```powershell
curl http://localhost:8000/health
```