# ============================================
# C盘项目数据清理脚本
# 请以管理员身份运行此脚本
# ============================================

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI工作系统 - C盘数据清理工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$paths = @(
    @{Path="$env:USERPROFILE\.astrbot"; Desc="AstrBot 旧数据 (已迁移到D盘)"},
    @{Path="$env:USERPROFILE\.openclaw"; Desc="OpenClaw 旧状态数据 (已迁移到D盘)"},
    @{Path="$env:LOCALAPPDATA\Programs\hermes-desktop"; Desc="Hermes Agent 旧安装 (已迁移到D盘)"},
    @{Path="$env:LOCALAPPDATA\OpenClaw Desktop"; Desc="OpenClaw 桌面版旧安装 (已迁移到D盘)"},
    @{Path="$env:APPDATA\npm"; Desc="旧 npm 全局包 (已迁移到D盘)"}
)

$totalSize = 0
foreach ($p in $paths) {
    if (Test-Path $p.Path) {
        $size = (Get-ChildItem $p.Path -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
        $sizeMB = if ($size) { [math]::Round($size/1MB, 1) } else { 0 }
        $totalSize += $size
        Write-Host "[待清理] $($p.Desc)" -ForegroundColor Yellow
        Write-Host "         路径: $($p.Path)"
        Write-Host "         大小: $sizeMB MB"
        Write-Host ""
    } else {
        Write-Host "[已清理] $($p.Desc)" -ForegroundColor Green
        Write-Host ""
    }
}

$totalMB = [math]::Round($totalSize/1MB, 1)
Write-Host "----------------------------------------"
Write-Host "  总计可释放空间: $totalMB MB" -ForegroundColor Yellow
Write-Host "----------------------------------------"
Write-Host ""

if ($totalSize -eq 0) {
    Write-Host "[OK] C盘已无项目相关残留数据，无需清理！" -ForegroundColor Green
    exit 0
}

$confirm = Read-Host "确认删除以上所有C盘旧数据? (输入 Y 确认, 其他键取消)"
if ($confirm -ne "Y" -and $confirm -ne "y") {
    Write-Host "[取消] 操作已取消" -ForegroundColor Red
    exit 0
}

Write-Host ""
Write-Host "开始清理..." -ForegroundColor Cyan

foreach ($p in $paths) {
    if (Test-Path $p.Path) {
        Write-Host "删除: $($p.Path)..." -NoNewline
        try {
            Remove-Item $p.Path -Recurse -Force -ErrorAction Stop
            Write-Host " [OK]" -ForegroundColor Green
        } catch {
            Write-Host " [FAIL] $_" -ForegroundColor Red
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  清理完成！" -ForegroundColor Green
Write-Host "  所有数据已安全迁移到 D:\mysoftware\thedouyin\deploy-stack\" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan