<#
.SYNOPSIS
    A股投研助手 - 一键安装配置脚本
.DESCRIPTION
    自动完成 Python 虚拟环境创建、依赖安装、配置文件生成
.NOTES
    需要以管理员或普通用户权限运行
#>

param(
    [string]$PythonExe = "python",
    [string]$ProjectRoot = $PSScriptRoot | Split-Path -Parent
)

$ErrorActionPreference = "Stop"
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  A股投研助手 - 安装配置脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. 检查 Python 版本
Write-Host "[1/6] 检查 Python 版本..." -ForegroundColor Yellow
$pyVersion = & $PythonExe --version 2>&1
Write-Host "  Python: $pyVersion"
if ($pyVersion -notmatch "3\.(1[1-9]|[2-9]\d)") {
    Write-Host "  错误: 需要 Python 3.11+, 当前版本不满足" -ForegroundColor Red
    Write-Host "  下载地址: https://www.python.org/downloads/"
    exit 1
}

# 2. 创建虚拟环境
Write-Host ""
Write-Host "[2/6] 创建虚拟环境..." -ForegroundColor Yellow
$venvPath = Join-Path $ProjectRoot ".venv-vibe"
if (Test-Path $venvPath) {
    Write-Host "  虚拟环境已存在: $venvPath"
} else {
    & $PythonExe -m venv $venvPath
    Write-Host "  虚拟环境已创建: $venvPath"
}

$venvPython = Join-Path $venvPath "Scripts\python.exe"
$venvPip = Join-Path $venvPath "Scripts\pip.exe"

# 3. 安装 Vibe-Trading
Write-Host ""
Write-Host "[3/6] 安装 Vibe-Trading..." -ForegroundColor Yellow
& $venvPip install vibe-trading-ai --quiet 2>&1 | Out-Null
Write-Host "  Vibe-Trading 安装完成"

# 4. 克隆 TradingAgents-CN
Write-Host ""
Write-Host "[4/6] 检查 TradingAgents-CN..." -ForegroundColor Yellow
$taPath = Join-Path $ProjectRoot "TradingAgents-CN"
if (Test-Path $taPath) {
    Write-Host "  TradingAgents-CN 已存在: $taPath"
} else {
    Push-Location $ProjectRoot
    git clone https://github.com/hsliuping/TradingAgents-CN.git
    Pop-Location
    Write-Host "  TradingAgents-CN 已克隆"
}

# 安装 TradingAgents-CN 额外依赖
Write-Host "  安装 TradingAgents-CN 依赖..."
& $venvPip install langchain-experimental stockstats feedparser parsel baostook dashscope chromadb --quiet 2>&1 | Out-Null

# 5. 生成配置文件
Write-Host ""
Write-Host "[5/6] 生成配置文件..." -ForegroundColor Yellow
$envExample = Join-Path $ProjectRoot "config\.env.example"
$envFile = Join-Path $ProjectRoot "config\.env"
if (-not (Test-Path $envFile)) {
    Copy-Item $envExample $envFile
    Write-Host "  配置文件已生成: config\.env"
    Write-Host "  请编辑此文件填入你的 DeepSeek API Key" -ForegroundColor Yellow
} else {
    Write-Host "  配置文件已存在: config\.env"
}

# Vibe-Trading 配置
$vibeConfigDir = Join-Path $env:USERPROFILE ".vibe-trading"
if (-not (Test-Path $vibeConfigDir)) {
    New-Item -ItemType Directory -Force -Path $vibeConfigDir | Out-Null
}
$vibeEnv = Join-Path $vibeConfigDir ".env"
if (-not (Test-Path $vibeEnv)) {
    @"
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
LANGCHAIN_MODEL_NAME=deepseek-chat
TUSHARE_TOKEN=
"@ | Out-File $vibeEnv -Encoding UTF8
    Write-Host "  Vibe-Trading 配置已生成: $vibeEnv"
}

# 6. 验证安装
Write-Host ""
Write-Host "[6/6] 验证安装..." -ForegroundColor Yellow
Write-Host "  Vibe-Trading: " -NoNewline
& $venvPython -c "import vibe_trading; print('OK')" 2>&1
Write-Host "  TradingAgents: " -NoNewline
& $venvPython -c "import sys; sys.path.insert(0, r'$taPath'); from tradingagents.graph.trading_graph import TradingAgentsGraph; print('OK')" 2>&1

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  安装完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "下一步:" -ForegroundColor Cyan
Write-Host "  1. 编辑 config\.env 填入 DeepSeek API Key"
Write-Host "  2. 编辑 $vibeEnv 填入相同的 API Key"
Write-Host "  3. 运行示例: python examples\analyze_stock.py 000001"
Write-Host ""
Write-Host "OpenClaw 安装请参考: https://docs.openclaw.ai/quickstart"
