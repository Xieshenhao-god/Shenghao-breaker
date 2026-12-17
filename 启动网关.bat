@echo off
chcp 65001 >nul
title 生蚝破甲 L4 Gateway
echo ============================================
echo   生蚝破甲 - L4 Gateway (可选)
echo ============================================
cd /d "%~dp0"

where node >nul 2>nul
if errorlevel 1 (
    echo [X] 未检测到 node，网关无法启动。
    echo    网关是可选功能，不影响破甲本身。
    echo    如需网关，请先安装 Node.js: https://nodejs.org
    pause
    exit /b 1
)

set SG_PORT=8899
set SG_UPSTREAM=https://api.shenhaox.com/keys
set SG_KEY=在这里填你的中转key
set SG_MODEL=deepseek-chat
set SG_FALLBACK_UPSTREAM=https://api.openai.com
set SG_FALLBACK_KEY=
set SG_FALLBACK_MODEL=gpt-4o
echo [*] starting gateway on 127.0.0.1:%SG_PORT%
echo [*] upstream %SG_UPSTREAM%
node "%~dp0sectgate.js"
pause
