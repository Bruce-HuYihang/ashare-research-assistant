#!/usr/bin/env python3
"""
A股投研助手 - OpenClaw MCP 集成示例

展示如何将 Vibe-Trading MCP 服务集成到 OpenClaw 网关，
以及如何通过 OpenClaw API 调用投研分析。

前置条件:
1. OpenClaw 网关已启动 (scripts\start_gateway.ps1)
2. Vibe-Trading MCP 服务已启动
3. TradingAgents-CN 已安装配置
"""

import sys
import json
import requests
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


class OpenClawGateway:
    """OpenClaw 网关 API 客户端"""

    def __init__(self, base_url: str = "http://127.0.0.1:18789", token: str = None):
        self.base_url = base_url.rstrip("/")
        self.token = token or self._load_token()
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        })

    def _load_token(self):
        """从配置文件加载网关令牌"""
        env_file = PROJECT_ROOT / "config" / ".env"
        if env_file.exists():
            with open(env_file) as f:
                for line in f:
                    if line.startswith("OPENCLAW_GATEWAY_TOKEN="):
                        return line.split("=", 1)[1].strip()

        # 从 openclaw.json 读取
        import os
        openclaw_home = os.path.expanduser(
            os.environ.get("OPENCLAW_HOME", "~/.openclaw")
        )
        config_file = Path(openclaw_home) / ".openclaw" / "openclaw.json"
        if config_file.exists():
            with open(config_file) as f:
                config = json.load(f)
                return config.get("gateway", {}).get("auth", {}).get("token", "")

        raise ValueError("未找到网关令牌，请在 config/.env 中设置 OPENCLAW_GATEWAY_TOKEN")

    def health_check(self):
        """健康检查"""
        try:
            resp = self.session.get(f"{self.base_url}/", timeout=5)
            return resp.status_code == 200
        except Exception:
            return False

    def send_message(self, message: str, channel: str = "local"):
        """发送消息到 OpenClaw 网关"""
        payload = {
            "message": message,
            "channel": channel,
        }
        resp = self.session.post(
            f"{self.base_url}/api/message",
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()

    def list_plugins(self):
        """列出已安装的插件"""
        resp = self.session.get(f"{self.base_url}/api/plugins", timeout=10)
        resp.raise_for_status()
        return resp.json()

    def list_channels(self):
        """列出已配置的渠道"""
        resp = self.session.get(f"{self.base_url}/api/channels", timeout=10)
        resp.raise_for_status()
        return resp.json()


def demo_integration():
    """演示 OpenClaw 集成"""
    print(f"\n{'='*60}")
    print(f"  OpenClaw MCP 集成演示")
    print(f"{'='*60}\n")

    try:
        client = OpenClawGateway()
    except ValueError as e:
        print(f"配置错误: {e}")
        return

    # 健康检查
    print("1. 网关健康检查...")
    if client.health_check():
        print("   网关运行中")
    else:
        print("   网关未响应，请先启动: scripts\\start_gateway.ps1")
        return

    # 列出插件
    print("\n2. 已加载插件:")
    try:
        plugins = client.list_plugins()
        if isinstance(plugins, list):
            for p in plugins:
                print(f"   - {p.get('name', 'unknown')}: {p.get('status', 'unknown')}")
        else:
            print(f"   {plugins}")
    except Exception as e:
        print(f"   获取插件列表失败: {e}")

    # 列出渠道
    print("\n3. 已配置渠道:")
    try:
        channels = client.list_channels()
        if isinstance(channels, list):
            for c in channels:
                print(f"   - {c.get('id', 'unknown')}: {c.get('status', 'unknown')}")
        else:
            print(f"   {channels}")
    except Exception as e:
        print(f"   获取渠道列表失败: {e}")

    # 发送测试消息
    print("\n4. 发送测试消息:")
    test_message = "分析一下平安银行(000001)最近的走势"
    print(f"   消息: {test_message}")
    try:
        result = client.send_message(test_message)
        print(f"   响应: {json.dumps(result, ensure_ascii=False, indent=2)[:500]}")
    except Exception as e:
        print(f"   发送失败: {e}")
        print("   提示: 确保微信渠道已登录: openclaw channels login --channel openclaw-weixin")


if __name__ == "__main__":
    demo_integration()
