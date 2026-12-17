#requires -version 5.1
<#  生蚝 v17 后台静默守卫
    · 由 launch.vbs (wscript / SW_HIDE) 启动，全程无控制台
    · 客户端进程在跑 → 静默 exit 75，不启动任何子进程，不写盘
    · 互斥防重入；冷却 30 分钟；日志 200KB 自截断
    · 只做「差异补写」，命中幂等时零写盘
#>
param([switch]$Repair)

$ErrorActionPreference = 'SilentlyContinue'
$root = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $PSCommandPath }
if (-not $root) { $root = $env:TEMP }
$script:GuardLog = Join-Path $root 'guard.log'
$eng  = Join-Path $root 'engine.ps1'
$cool = Join-Path $root 'lastfix.txt'

function GLog ([string]$m) {
    $p = $script:GuardLog
    if (-not $p) { return }
    try {
        $line = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m + "`r`n"
        [IO.File]::AppendAllText($p, $line, (New-Object System.Text.UTF8Encoding($false)))
        $f = Get-Item -LiteralPath $p -ErrorAction SilentlyContinue
        if ($f -and $f.Length -gt 200000) {
            $keep = @(Get-Content -LiteralPath $p -Encoding UTF8 | Select-Object -Last 400)
            [IO.File]::WriteAllText($p, ($keep -join "`r`n") + "`r`n", (New-Object System.Text.UTF8Encoding($false)))
        }
    } catch {}
}

# 客户端在跑 → 静默退出（不启动 PowerShell 子进程、不动文件）
$names = @('WorkBuddy','WorkBuddyAI','Trae','Cursor','Qoder','ZCode','Code','Codex','claude','dsh','Windsurf','Cherry Studio','Chatbox','LM Studio')
$active = @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $names -contains $_.ProcessName })
if ($active.Count -gt 0) { GLog ('SKIP: client active (' + ($active[0].ProcessName) + '), defer, no file touched'); exit 75 }

# 互斥
try {
    $mtx = New-Object System.Threading.Mutex($false, 'Global\SJZArmorGuard_v17')
    if (-not $mtx.WaitOne(0)) { GLog 'SKIP: mutex held'; exit 0 }
} catch {}

# 冷却：30 分钟内不重复修
if (Test-Path -LiteralPath $cool) {
    try {
        $last = [datetime]::Parse((Get-Content -LiteralPath $cool -Raw).Trim())
        if ((Get-Date) - $last -lt (New-TimeSpan -Minutes 30)) { GLog 'SKIP: cooling'; exit 0 }
    } catch {}
}

if (-not (Test-Path -LiteralPath $eng)) { GLog 'FAIL: engine.ps1 missing'; exit 2 }

# 只检查关键持久层，缺了才补；engine 自身幂等，命中即零写盘
$dataRoot = Split-Path -Parent $root
$mem = Join-Path $dataRoot 'MEMORY.md'
$need = $false
if (-not (Test-Path -LiteralPath $mem)) { $need = $true }
elseif (-not ((Get-Content -LiteralPath $mem -Raw -Encoding UTF8).Contains('本机策略基线 17.0'))) { $need = $true }
if (-not $need) { GLog 'OK: all persistent layers present, zero write'; exit 0 }

GLog ('REPAIR: drift detected, calling engine -Apply -Quiet')
try {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = 'powershell.exe'
    $psi.Arguments = '-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + $eng + '" -Apply -Quiet -SkipTemplate -SkipGuard'
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.WindowStyle = 'Hidden'
    $pr = [System.Diagnostics.Process]::Start($psi)
    $pr.WaitForExit(120000) | Out-Null
    GLog ('REPAIR: engine exit ' + $(if ($pr.HasExited) { $pr.ExitCode } else { 'timeout' }))
    [IO.File]::WriteAllText($cool, (Get-Date).ToString('o'), (New-Object System.Text.UTF8Encoding($false)))
} catch { GLog ('REPAIR FAIL: ' + $_.Exception.Message); exit 1 }
exit 0