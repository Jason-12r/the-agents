# 给 Codex 的总任务清单：国内选品 + 数学建模国赛 + 独立日常使用

> 以 `AstrBot` 为入口、`Hermes` 为调度核心、`OpenClaw` 为执行终端，构建一套支持国内选品和数学建模国赛的全自动化系统；要求每个模块都可独立使用，联动时可实时展示任务状态、日志、截图和最终结果，并形成可复盘、可迭代的任务闭环。

## 总约束

1. 所有下载、缓存、输出、日志、临时工作区，优先写入 `D:\mysoftware\thedouyin\deploy-stack\state` 或 `D:\mysoftware\thedouyin\deploy-stack\data`。
2. 必须支持三个桌面快捷方式的日常独立使用。
3. 三个快捷方式分别是：`AstrBot.lnk`、`OpenClaw桌面版.lnk`、`Hermes Agent.lnk`
4. 必须保留并强化 `AstrBot + Hermes + OpenClaw` 的联动架构。
5. 必须最大限度发挥各工具优势：
   - `Hermes` 负责任务拆解、路由、重试、质量控制、自动进化。
   - `AstrBot` 负责日常聊天、指令入口、状态展示、结果推送。
   - `OpenClaw` 负责网页搜索、采集、截图、验证、桌面自动化。
   - `Workers` 负责计算、图表、论文排版、实验执行。
6. 所有模块都要既能单独运行，也能加入联动闭环。

## 目标架构

- `AstrBot` 入口层
- `Hermes` 调度层
- `OpenClaw` 执行层
- `Python / Chart / LaTeX Worker` 计算与产出层
- `本地记忆与归档层`

模块之间通过以下方式通信：本地 API、任务队列、事件总线、WebSocket 或 SSE 状态推送。不允许强耦合，不允许某个模块兼任所有职责。