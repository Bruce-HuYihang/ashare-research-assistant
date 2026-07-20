<#
.SYNOPSIS
    运行 A 股投研分析
.DESCRIPTION
    调用 TradingAgents-CN 对指定股票进行多 Agent 投研分析
.EXAMPLE
    .\run_analysis.ps1 -Ticker 000001 -Date 2026-07-17
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$Ticker,
    
    [string]$Date = (Get-Date).ToString("yyyy-MM-dd"),
    
    [ValidateSet("market", "fundamentals", "market,fundamentals")]
    [string]$Analysts = "market,fundamentals",
    
    [string]$ProjectRoot = $PSScriptRoot | Split-Path -Parent
)

$ErrorActionPreference = "Stop"

# 加载配置
$envFile = Join-Path $ProjectRoot "config\.env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        if ($_ -match "^([^#=]+)=(.*)$") {
            $key = $matches[1].Trim()
            $value = $matches[2].Trim()
            [Environment]::SetEnvironmentVariable($key, $value, "Process")
        }
    }
}

$venvPython = Join-Path $ProjectRoot ".venv-vibe\Scripts\python.exe"
$taPath = Join-Path $ProjectRoot "TradingAgents-CN"

if (-not (Test-Path $venvPython)) {
    Write-Host "错误: 虚拟环境不存在，请先运行 scripts\setup.ps1" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $taPath)) {
    Write-Host "错误: TradingAgents-CN 不存在，请先运行 scripts\setup.ps1" -ForegroundColor Red
    exit 1
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  A股投研分析" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  股票代码: $Ticker"
Write-Host "  分析日期: $Date"
Write-Host "  分析师:   $Analysts"
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 运行分析
$analystList = $Analysts.Split(",").Trim()
$analystArgs = $analystList | ForEach-Object { "`"$_`"" }
$analystArray = "[$($analystArgs -join ", ")]"

$script = @"
import sys
sys.path.insert(0, r'$taPath')
from dotenv import load_dotenv
load_dotenv(r'$envFile')

from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.graph.trading_graph import TradingAgentsGraph

config = DEFAULT_CONFIG.copy()
config.update({
    'llm_provider': 'deepseek',
    'llm_model': 'deepseek-chat',
    'quick_think_llm': 'deepseek-chat',
    'deep_think_llm': 'deepseek-chat',
    'backend_url': 'https://api.deepseek.com',
    'max_debate_rounds': 1,
    'max_risk_discuss_rounds': 1,
})

ta = TradingAgentsGraph(
    selected_analysts=$analystArray,
    config=config,
    debug=True,
)

result = ta.propagate('$Ticker', '$Date')
print(result)
"@

& $venvPython -c $script
