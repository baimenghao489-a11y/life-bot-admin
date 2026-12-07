-- ============================================
-- 馨乐惠 实时监控看板 — 初始化 SQL
-- 用法：Get-Content xhl_dashboard.sql -Raw | docker exec -i ruoyi-mysql mysql -uroot -p
-- ============================================

USE ruoyi-fastapi;
SET NAMES utf8mb4;

-- 菜单：XHL AI 运营 → 监控看板（设为首页）
SET @xhlParentId = (SELECT menu_id FROM sys_menu WHERE menu_name = 'XHL AI 运营' LIMIT 1);

-- 看板：order_num=0 让它排在最上面
INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES
  ('监控看板', @xhlParentId, 0, 'dashboard', 'xhl/ai/dashboard/index', 1, 0, 'C', '0', '0', 'xhl:ai:dashboard:view', 'dashboard', 'admin', NOW(), '实时监控大屏');

-- 授权
INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 1, menu_id FROM sys_menu WHERE menu_name = '监控看板';

INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 2, m.menu_id FROM sys_menu m
INNER JOIN sys_role r ON r.role_id = 2
WHERE m.menu_name = '监控看板';

-- 验证
SELECT menu_id, menu_name, perms, menu_type, order_num FROM sys_menu
WHERE menu_name IN ('XHL AI 运营', '监控看板', 'AI 对话日志', 'Token 用量', '商品管理', '用户标签')
ORDER BY parent_id, order_num;
