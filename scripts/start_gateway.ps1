<#
.SYNOPSIS
    启动 OpenClaw 网关
.DESCRIPTION
    设置环境变量并启动 OpenClaw Gateway
#>

param(
    [int]$Port = 18789,
    [string]$OpenClawHome = (Join-Path $env:USERPROFILE ".openclaw")
)

$ErrorActionPreference = "Stop"

# 设置环境变量
$env:OPENCLAW_HOME = $OpenClawHome
$env:OPENCLAW_ALLOW_MULTI_GATEWAY = "1"

# 临时目录（避免沙箱权限问题）
$tempDir = Join-Path $env:TEMP "openclaw"
if (-not (Test-Path $tempDir)) {
    New-Item -ItemType Directory -Force -Path $tempDir | Out-Null
}
$env:TEMP = $tempDir
$env:TMP = $tempDir

Write-Host "启动 OpenClaw 网关..." -ForegroundColor Cyan
Write-Host "  OPENCLAW_HOME: $env:OPENCLAW_HOME"
Write-Host "  端口: $Port"
Write-Host ""

# 查找 openclaw 命令
$openclawCmd = Get-Command openclaw -ErrorAction SilentlyContinue
if (-not $openclawCmd) {
    # 尝试常见路径
    $paths = @(
        "D:\OpenClaw\npm-global\openclaw.ps1",
        "$env:APPDATA\npm\openclaw.ps1",
        "$env:USERPROFILE\.openclaw\bin\openclaw.ps1"
    )
    foreach ($p in $paths) {
        if (Test-Path $p) {
            $openclawCmd = $p
            break
        }
    }
}

if (-not $openclawCmd) {
    Write-Host "错误: 未找到 openclaw 命令" -ForegroundColor Red
    Write-Host "请先安装 OpenClaw: https://docs.openclaw.ai/quickstart"
    exit 1
}

Write-Host "使用: $openclawCmd"
Write-Host ""

# 启动网关
& $openclawCmd gateway run --port $Port --verbose
