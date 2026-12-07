-- ============================================
-- 馨乐惠 用户长期记忆 — 初始化 SQL
-- 用法：Get-Content xhl_user_memory.sql -Raw | docker exec -i ruoyi-mysql mysql -uroot -p
-- ============================================

USE ruoyi-fastapi;
SET NAMES utf8mb4;

DROP TABLE IF EXISTS `xhl_user_memory`;

CREATE TABLE `xhl_user_memory` (
    `id`            BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `user_id`       VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '用户ID',
    `memory_key`    VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '记忆键（如 age/health/family）',
    `memory_value`  TEXT                  DEFAULT NULL COMMENT '记忆值',
    `category`      VARCHAR(32)           DEFAULT 'profile' COMMENT '分类 profile/health/preference/relationship',
    `source`        VARCHAR(32)  NOT NULL DEFAULT 'manual' COMMENT '来源 manual/auto/ai/extracted',
    `confidence`    DECIMAL(3,2) NOT NULL DEFAULT 1.00 COMMENT '置信度 0-1',
    `is_active`     TINYINT      NOT NULL DEFAULT 1 COMMENT '0=作废 1=生效',
    `created_at`    DATETIME              DEFAULT NULL COMMENT '创建时间',
    `updated_at`    DATETIME              DEFAULT NULL COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `idx_xhl_memory_user_key` (`user_id`, `memory_key`),
    KEY `idx_xhl_memory_user` (`user_id`),
    KEY `idx_xhl_memory_category` (`category`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 用户长期记忆';

-- 菜单
SET @xhlParentId = (SELECT menu_id FROM sys_menu WHERE menu_name = 'XHL AI 运营' LIMIT 1);

INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES
  ('用户记忆', @xhlParentId, 5, 'userMemory', 'xhl/ai/userMemory/index', 1, 0, 'C', '0', '0', 'xhl:ai:memory:list', 'memory', 'admin', NOW(), '用户长期记忆'),
  ('记忆新增', @xhlParentId, 14, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:memory:add', '#', 'admin', NOW(), ''),
  ('记忆编辑', @xhlParentId, 15, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:memory:edit', '#', 'admin', NOW(), ''),
  ('记忆删除', @xhlParentId, 16, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:memory:remove', '#', 'admin', NOW(), '');

-- 授权
INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 1, menu_id FROM sys_menu WHERE menu_name IN ('用户记忆','记忆新增','记忆编辑','记忆删除');

INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 2, m.menu_id FROM sys_menu m
INNER JOIN sys_role r ON r.role_id = 2
WHERE m.menu_name IN ('用户记忆','记忆新增','记忆编辑','记忆删除');

-- 验证
SELECT menu_id, menu_name, perms FROM sys_menu
WHERE menu_name LIKE '%记忆%' ORDER BY parent_id, order_num;
