#!/usr/bin/env python3
"""
A股投研助手 - 多 Agent 股票分析示例

使用 TradingAgents-CN 对指定 A 股进行多角色投研分析，
包括技术面、基本面、多空辩论、风险评估和最终投资建议。

用法:
    python analyze_stock.py 000001 2026-07-17
    python analyze_stock.py 600519  # 默认使用今天日期
"""

import sys
import os
from pathlib import Path
from datetime import datetime

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
TA_PATH = PROJECT_ROOT / "TradingAgents-CN"


def load_config():
    """加载环境变量配置"""
    env_file = PROJECT_ROOT / "config" / ".env"
    if env_file.exists():
        from dotenv import load_dotenv
        load_dotenv(env_file, override=True)

    # Vibe-Trading 配置目录
    vibe_env = Path.home() / ".vibe-trading" / ".env"
    if vibe_env.exists():
        from dotenv import load_dotenv
        load_dotenv(vibe_env, override=True)


def analyze_stock(ticker: str, trade_date: str, analysts: list = None):
    """运行多 Agent 投研分析

    Args:
        ticker: 股票代码（不含交易所后缀），如 "000001"、"600519"
        trade_date: 分析日期，格式 YYYY-MM-DD
        analysts: 分析师列表，默认为 ["market", "fundamentals"]
    """
    if analysts is None:
        analysts = ["market", "fundamentals"]

    # 添加 TradingAgents-CN 到路径
    sys.path.insert(0, str(TA_PATH))

    from tradingagents.default_config import DEFAULT_CONFIG
    from tradingagents.graph.trading_graph import TradingAgentsGraph

    print(f"\n{'='*60}")
    print(f"  A股投研助手 - 多 Agent 分析")
    print(f"  股票代码: {ticker}")
    print(f"  分析日期: {trade_date}")
    print(f"  分析师:   {', '.join(analysts)}")
    print(f"{'='*60}\n")

    # 配置 DeepSeek
    config = DEFAULT_CONFIG.copy()
    config.update({
        "llm_provider": "deepseek",
        "llm_model": "deepseek-chat",
        "quick_think_llm": "deepseek-chat",
        "deep_think_llm": "deepseek-chat",
        "backend_url": "https://api.deepseek.com",
        "max_debate_rounds": 1,
        "max_risk_discuss_rounds": 1,
    })

    print("正在初始化分析系统...")
    print("（首次运行需要加载模型和数据源，可能需要 30 秒）\n")

    # 创建分析图
    ta = TradingAgentsGraph(
        selected_analysts=analysts,
        config=config,
        debug=True,
    )

    print("分析系统初始化完成，开始运行多 Agent 分析...\n")

    # 执行分析
    try:
        result = ta.propagate(ticker, trade_date)
        print(f"\n{'='*60}")
        print("分析完成！结果如下：")
        print(f"{'='*60}\n")

        if result:
            if isinstance(result, dict):
                for key, value in result.items():
                    if key.startswith("__"):
                        continue
                    print(f"\n--- {key} ---")
                    if isinstance(value, str):
                        print(value[:3000])
                    else:
                        print(str(value)[:3000])
            else:
                print(str(result)[:5000])

        return result

    except Exception as e:
        print(f"\n分析过程中出错: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    # 解析命令行参数
    if len(sys.argv) < 2:
        print("用法: python analyze_stock.py <股票代码> [日期]")
        print("示例: python analyze_stock.py 000001 2026-07-17")
        sys.exit(1)

    ticker = sys.argv[1]
    trade_date = sys.argv[2] if len(sys.argv) > 2 else datetime.now().strftime("%Y-%m-%d")

    # 加载配置
    load_config()

    # 运行分析
    result = analyze_stock(ticker, trade_date)

    if result is not None:
        print(f"\n\n分析成功完成！")
    else:
        print(f"\n\n分析失败，请检查错误信息。")
