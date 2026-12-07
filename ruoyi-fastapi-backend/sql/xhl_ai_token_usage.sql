-- ============================================
-- 馨乐惠 AI Token 用量统计 — 初始化 SQL
-- 用法（在 PowerShell）：
--   Get-Content xhl_ai_token_usage.sql -Raw | docker exec -i ruoyi-mysql mysql -uroot -p
--   （mysql 会提示输入密码）
-- ============================================

USE ruoyi-fastapi;
SET NAMES utf8mb4;

DROP TABLE IF EXISTS `xhl_ai_token_usage`;

CREATE TABLE `xhl_ai_token_usage` (
    `id`                BIGINT        NOT NULL AUTO_INCREMENT COMMENT '主键',
    `conversation_id`   VARCHAR(64)   NOT NULL DEFAULT '' COMMENT '业务会话ID',
    `message_id`        BIGINT                 DEFAULT NULL COMMENT '关联消息 ID',
    `user_id`           VARCHAR(64)   NOT NULL DEFAULT '' COMMENT '用户ID',
    `user_nickname`     VARCHAR(64)            DEFAULT NULL COMMENT '用户昵称',
    `model_code`        VARCHAR(64)   NOT NULL DEFAULT '' COMMENT '模型标识',
    `provider`          VARCHAR(32)   NOT NULL DEFAULT 'ark' COMMENT '厂商',
    `prompt_tokens`     INT           NOT NULL DEFAULT 0 COMMENT '输入 token',
    `completion_tokens` INT           NOT NULL DEFAULT 0 COMMENT '输出 token',
    `total_tokens`      INT           NOT NULL DEFAULT 0 COMMENT '总 token',
    `cost_cny`          DECIMAL(10,4) NOT NULL DEFAULT 0 COMMENT '折算费用（元）',
    `status`            TINYINT       NOT NULL DEFAULT 0 COMMENT '0=成功 1=失败',
    `duration_ms`       INT           NOT NULL DEFAULT 0 COMMENT '响应耗时',
    `created_at`        DATETIME               DEFAULT NULL COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_xhl_token_created` (`created_at`),
    KEY `idx_xhl_token_user`    (`user_id`, `created_at`),
    KEY `idx_xhl_token_model`   (`model_code`, `created_at`),
    KEY `idx_xhl_token_conv`    (`conversation_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 AI Token 用量';

-- 菜单：XHL AI 运营 → Token 用量
SET @xhlParentId = (SELECT menu_id FROM sys_menu WHERE menu_name = 'XHL AI 运营' LIMIT 1);

INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES
  ('Token 用量', @xhlParentId, 2, 'tokenUsage', 'xhl/ai/tokenUsage/index', 1, 0, 'C', '0', '0', 'xhl:ai:token:list', 'money', 'admin', NOW(), 'Token 用量统计'),
  ('Token 概览', @xhlParentId, 5, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:token:overview', '#', 'admin', NOW(), '');

-- 授权
INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 1, menu_id FROM sys_menu WHERE menu_name IN ('Token 用量','Token 概览');

INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 2, m.menu_id FROM sys_menu m
INNER JOIN sys_role r ON r.role_id = 2
WHERE m.menu_name IN ('Token 用量','Token 概览');

-- 验证
SELECT menu_id, menu_name, perms, menu_type FROM sys_menu
WHERE menu_name LIKE '%Token%' ORDER BY parent_id, order_num;
