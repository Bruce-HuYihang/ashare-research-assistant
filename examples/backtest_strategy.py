#!/usr/bin/env python3
"""
A股投研助手 - 策略回测示例

使用 Vibe-Trading 对 A 股策略进行自然语言回测。
支持通过自然语言描述策略，自动生成代码并运行回测。

用法:
    python backtest_strategy.py
    python backtest_strategy.py --prompt "回测 600519 的 RSI 策略"
"""

import sys
import os
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
VENV_PYTHON = PROJECT_ROOT / ".venv-vibe" / "Scripts" / "python.exe"
VIBE_TRADING = PROJECT_ROOT / ".venv-vibe" / "Scripts" / "vibe-trading.exe"


def run_backtest(prompt: str = None):
    """运行策略回测

    Args:
        prompt: 自然语言策略描述，如果为 None 则使用默认策略
    """
    if prompt is None:
        prompt = "回测 000001.SZ 的 20/50 日均线交叉策略，2024 年全年，初始资金 100000"

    print(f"\n{'='*60}")
    print(f"  A股投研助手 - 策略回测")
    print(f"{'='*60}")
    print(f"  策略: {prompt}")
    print(f"{'='*60}\n")

    if not VIBE_TRADING.exists():
        print("错误: Vibe-Trading 未安装")
        print("请先运行: scripts\\setup.ps1")
        sys.exit(1)

    # 运行回测
    cmd = [str(VIBE_TRADING), "run", "-p", prompt]
    print(f"执行命令: {' '.join(cmd)}\n")

    try:
        result = subprocess.run(
            cmd,
            capture_output=False,
            text=True,
            encoding="utf-8",
        )
        print(f"\n回测完成，退出码: {result.returncode}")
    except Exception as e:
        print(f"回测失败: {e}")
        sys.exit(1)


def start_mcp_server():
    """启动 Vibe-Trading MCP 服务（供 OpenClaw 调用）"""
    print(f"\n{'='*60}")
    print(f"  启动 Vibe-Trading MCP 服务")
    print(f"{'='*60}\n")

    if not VIBE_TRADING.exists():
        print("错误: Vibe-Trading 未安装")
        sys.exit(1)

    cmd = [str(VIBE_TRADING), "mcp"]
    print(f"执行命令: {' '.join(cmd)}")
    print("MCP 服务启动后，OpenClaw 可通过 stdio 调用 27 个工具\n")

    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\nMCP 服务已停止")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="A股投研助手 - 策略回测")
    parser.add_argument("--prompt", "-p", type=str, help="自然语言策略描述")
    parser.add_argument("--mcp", action="store_true", help="启动 MCP 服务而非回测")

    args = parser.parse_args()

    if args.mcp:
        start_mcp_server()
    else:
        run_backtest(args.prompt)
