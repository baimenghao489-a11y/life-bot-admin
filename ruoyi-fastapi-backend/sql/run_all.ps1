# 一键跑完所有 XHL AI Ops 的 SQL
# 用法：在 PowerShell 里跑
#   .\ruoyi-fastapi-backend\sql\run_all.ps1

$ErrorActionPreference = "Continue"  # 关键：mysql 的 "Using a password" 警告不让脚本中断
$dir = $PSScriptRoot
$files = @(
  "xhl_ai_chat_log.sql",
  "xhl_ai_token_usage.sql",
  "xhl_product.sql",
  "xhl_user_tag.sql",
  "xhl_dashboard.sql",
  "xhl_user_memory.sql"
)

# ── 清理旧菜单记录（保证幂等：sys_menu.menu_name 没有 unique key，单纯 INSERT IGNORE 会重复）──
Write-Host "▶ 清理旧 xhl 菜单与角色授权..." -ForegroundColor Cyan
$cleanupSql = @"
DELETE FROM sys_role_menu WHERE menu_id IN (
  SELECT menu_id FROM sys_menu
  WHERE menu_name = 'XHL AI 运营'
     OR menu_name LIKE 'AI 对话%'
     OR menu_name LIKE 'Token%'
     OR menu_name LIKE '商品%'
     OR menu_name LIKE '标签%'
     OR menu_name LIKE '用户记忆%'
     OR menu_name = '监控看板'
);
DELETE FROM sys_menu WHERE menu_name = 'XHL AI 运营'
     OR menu_name LIKE 'AI 对话%'
     OR menu_name LIKE 'Token%'
     OR menu_name LIKE '商品%'
     OR menu_name LIKE '标签%'
     OR menu_name LIKE '用户记忆%'
     OR menu_name = '监控看板';
"@
$null = $cleanupSql | docker exec -i ruoyi-mysql mysql -uroot -proot ruoyi-fastapi 2>$null
if ($LASTEXITCODE -eq 0) { Write-Host "  ✓ 清理完成" -ForegroundColor Green } else { Write-Host "  ❌ 清理失败" -ForegroundColor Red }

foreach ($f in $files) {
  $path = Join-Path $dir $f
  if (-not (Test-Path $path)) {
    Write-Host "❌ 找不到 $f" -ForegroundColor Red
    continue
  }
  Write-Host "▶ 跑 $f ..." -ForegroundColor Cyan
  # 跑 SQL，丢弃输出（exit code 0 = 成功，非 0 = 失败）
  $null = Get-Content $path -Raw | docker exec -i ruoyi-mysql mysql -uroot -proot ruoyi-fastapi 2>$null
  if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ 完成" -ForegroundColor Green
  } else {
    Write-Host "  ❌ 失败 (exit=$LASTEXITCODE)" -ForegroundColor Red
  }
}

Write-Host ""
Write-Host "=== 验证菜单 ===" -ForegroundColor Cyan
docker exec ruoyi-mysql mysql -uroot -proot ruoyi-fastapi -e "SELECT menu_id, menu_name, perms, menu_type, order_num FROM sys_menu WHERE menu_name IN ('XHL AI 运营','监控看板','AI 对话日志','Token 用量','商品管理','用户标签','用户记忆') ORDER BY parent_id, order_num;" 2>$null

