# A股投研助手

> 基于 OpenClaw + TradingAgents-CN + Vibe-Trading 的多 Agent A 股投研协作系统

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-2026.7.1-green.svg)](https://docs.openclaw.ai/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 项目简介

A股投研助手是一个**决策支持工具**（非自动交易系统），通过多 Agent 协作完成 A 股投研分析、策略回测和 IM 推送。系统遵循"AI 生成研究报告和策略建议，人工确认后手动执行交易"的原则。

### 核心能力

| 能力 | 实现方式 | 输出 |
|------|----------|------|
| 多角色投研分析 | TradingAgents-CN 多 Agent 辩论 | 分析师报告、多空辩论、风险评估、投资建议 |
| 策略回测验证 | Vibe-Trading 统计回测引擎 | 收益率、最大回撤、夏普比率、超额收益 |
| IM 推送交互 | OpenClaw + 微信/飞书 | 自然语言对话、报告推送、定时提醒 |

### 技术架构

```
用户（微信/飞书）
    ↓ 自然语言
OpenClaw Gateway（多 Agent 调度）
    ├─ TradingAgents-CN Agent（投研分析）
    │   ├─ 市场分析师（技术面）
    │   ├─ 基本面分析师（财务数据）
    │   ├─ 多空辩论（Bull vs Bear）
    │   ├─ 风险评估师
    │   └─ 投资组合经理（最终决策）
    └─ Vibe-Trading MCP（策略回测）
        ├─ 7 种回测引擎
        ├─ 74 项技能
        └─ SignalEngine 信号合约
```

## 快速开始

### 环境要求

- **Python 3.11+**（Vibe-Trading 和 TradingAgents-CN 共用）
- **Node.js 24+**（OpenClaw 网关）
- **DeepSeek API Key**（或其他 LLM 提供商）
- **Git**（克隆依赖项目）

### 1. 克隆本项目

```bash
git clone https://github.com/Bruce-HuYihang/ashare-research-assistant.git
cd ashare-research-assistant
```

### 2. 安装依赖项目

本项目作为集成层，需要分别安装三个核心依赖：

```powershell
# 克隆依赖项目
git clone https://github.com/hsliuping/TradingAgents-CN.git
git clone https://github.com/HKUDS/Vibe-Trading.git  # 或 pip install vibe-trading-ai

# 安装 OpenClaw（参考 https://docs.openclaw.ai/quickstart）
```

### 3. 配置环境变量

复制配置模板并填入你的 API Key：

```bash
cp config/.env.example config/.env
```

编辑 `config/.env`：

```env
# LLM Provider - DeepSeek
DEEPSEEK_API_KEY=sk-your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com

# OpenClaw Gateway
OPENCLAW_HOME=~/.openclaw
OPENCLAW_GATEWAY_TOKEN=your-gateway-token

# 项目路径
TRADINGAGENTS_PATH=./TradingAgents-CN
VIBE_TRADING_VENV=./.venv-vibe
```

### 4. 运行示例

```powershell
# 使用 PowerShell 脚本一键配置
.\scripts\setup.ps1

# 运行多 Agent 投研分析
python examples\analyze_stock.py 000001 2026-07-17

# 运行策略回测
python examples\backtest_strategy.py
```

## 项目结构

```
ashare-research-assistant/
├── README.md                          # 本文件
├── LICENSE                            # MIT 许可证
├── .gitignore                         # Git 忽略规则
├── config/                            # 配置文件
│   ├── .env.example                   # 环境变量模板
│   ├── openclaw.json.example          # OpenClaw 配置模板
│   └── tradingagents.env.example      # TradingAgents-CN 配置模板
├── scripts/                           # 自动化脚本
│   ├── setup.ps1                      # 一键安装配置脚本
│   ├── start_gateway.ps1              # 启动 OpenClaw 网关
│   └── run_analysis.ps1               # 运行投研分析
├── examples/                          # 示例代码
│   ├── analyze_stock.py               # 多 Agent 股票分析
│   ├── backtest_strategy.py           # 策略回测示例
│   └── mcp_integration.py             # MCP 服务集成
└── docs/                              # 文档
    └── ashare-research-assistant.html # 完整实施文档
```

## 核心组件

### 1. TradingAgents-CN 多 Agent 分析

基于 LangGraph 的多角色辩论系统，模拟真实投研团队的工作流程：

- **市场分析师**：技术面分析（MA、MACD、RSI、布林带等）
- **基本面分析师**：财务数据分析（ROE、PB、营收增长等）
- **多空辩论**：Bull（看多）vs Bear（看空）多轮辩论
- **风险评估师**：波动率、相关性、VaR 分析
- **投资组合经理**：综合所有信息给出最终决策

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

ta = TradingAgentsGraph(
    selected_analysts=["market", "fundamentals"],
    config={
        "llm_provider": "deepseek",
        "llm_model": "deepseek-chat",
        "backend_url": "https://api.deepseek.com",
    }
)

result = ta.propagate("000001", "2026-07-17")
# 返回：分析师报告 + 多空辩论 + 风险评估 + 最终建议
```

### 2. Vibe-Trading 策略回测

自然语言转策略 + 7 种回测引擎 + 统计验证：

```bash
vibe-trading run -p "回测 000001.SZ 的 20/50 日均线交叉策略，2024 年全年"
```

输出指标：总收益率、最大回撤、夏普比率、超额收益、胜率等。

Vibe-Trading 同时提供 MCP 服务（27 个工具），可被 OpenClaw Agent 调用。

### 3. OpenClaw 多 Agent 网关

OpenClaw 负责 IM 集成和 Agent 调度：

- **微信集成**：通过 `@tencent-weixin/openclaw-weixin` 插件
- **Agent 调度**：DAG 任务编排，支持并发和依赖管理
- **会话隔离**：`agents.list` + `bindings` + `sessionKey`
- **插件生态**：browser、canvas、file-transfer、memory-wiki 等

## 使用场景

### 场景一：个股深度分析

在微信中发送：
> 分析一下平安银行最近的走势

系统将：
1. 调用 TradingAgents-CN 运行多 Agent 分析
2. 生成技术面 + 基本面报告
3. 经过多空辩论和风险评估
4. 返回最终投资建议（买入/持有/卖出 + 目标价 + 置信度）

### 场景二：策略回测验证

在微信中发送：
> 回测茅台 2024 年的均线交叉策略

系统将：
1. 调用 Vibe-Trading MCP 服务
2. 解析自然语言生成策略代码
3. 运行回测并统计验证
4. 返回完整绩效报告

### 场景三：定时盘前推送

配置定时任务，每个交易日 9:00 自动推送：
- 大盘指数概览
- 持仓股票分析
- 市场热点扫描

## 风险声明

本项目仅作为**投研辅助工具**，不构成任何投资建议。AI 生成的分析报告可能存在偏差，所有投资决策请基于个人判断并自行承担风险。**本项目不提供自动交易功能。**

## 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| LLM | DeepSeek V3 | 性价比高的国产大模型 |
| Agent 框架 | LangChain + LangGraph | 多 Agent 编排 |
| 回测引擎 | Vibe-Trading (HKUDS) | 策略回测 + 统计验证 |
| 数据源 | AKShare | 免费 A 股数据 |
| IM 网关 | OpenClaw | 多 Agent 调度 + 微信集成 |
| 运行时 | Python 3.11 + Node.js 24 | 双语言运行环境 |

## 致谢

本项目基于以下开源项目构建：

- [TradingAgents-CN](https://github.com/hsliuping/TradingAgents-CN) - 多 Agent 投研分析框架
- [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) - 自然语言策略回测引擎
- [OpenClaw](https://docs.openclaw.ai/) - 多 Agent 协作网关
- [AKShare](https://akshare.akfamily.xyz/) - 免费金融数据接口

## License

[MIT](LICENSE)
