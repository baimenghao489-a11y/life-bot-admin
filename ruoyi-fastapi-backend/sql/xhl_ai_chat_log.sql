-- ============================================
-- 馨乐惠 AI Ops 模块 — 初始化 SQL
-- 在 RuoYi MySQL 库里执行
-- ============================================

USE ruoyi-fastapi;
SET NAMES utf8mb4;

-- ────────────────────────────────────────
-- AI 对话会话表
-- ────────────────────────────────────────
DROP TABLE IF EXISTS `xhl_ai_chat_message`;
DROP TABLE IF EXISTS `xhl_ai_chat_session`;

CREATE TABLE `xhl_ai_chat_session` (
    `id`              BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `conversation_id` VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '业务会话ID',
    `user_id`         VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '用户ID（mock_xxx / wx_xxx）',
    `user_nickname`   VARCHAR(64)           DEFAULT NULL COMMENT '用户昵称（快照）',
    `title`           VARCHAR(256) NOT NULL DEFAULT '新对话' COMMENT '会话标题',
    `scene`           VARCHAR(32)  NOT NULL DEFAULT 'default' COMMENT '场景',
    `message_count`   INT          NOT NULL DEFAULT 0 COMMENT '消息数',
    `first_message`   VARCHAR(512) NOT NULL DEFAULT '' COMMENT '首条消息（搜索/预览）',
    `last_message_at` DATETIME              DEFAULT NULL COMMENT '最后消息时间',
    `created_at`      DATETIME              DEFAULT NULL COMMENT '创建时间',
    `updated_at`      DATETIME              DEFAULT NULL COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `idx_xhl_ai_chat_session_cid` (`conversation_id`),
    KEY `idx_xhl_ai_chat_session_uid` (`user_id`),
    KEY `idx_xhl_ai_chat_session_lmt` (`last_message_at`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 AI 对话会话（admin 视角）';

-- ────────────────────────────────────────
-- AI 对话消息表
-- ────────────────────────────────────────
CREATE TABLE `xhl_ai_chat_message` (
    `id`              BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `conversation_id` VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '业务会话ID',
    `role`            VARCHAR(16)  NOT NULL DEFAULT 'user' COMMENT '角色 user/assistant/system',
    `content`         TEXT                  DEFAULT NULL COMMENT '消息内容',
    `product_ids`     JSON                  DEFAULT NULL COMMENT '推荐商品ID列表',
    `raw_events`      JSON                  DEFAULT NULL COMMENT '原始事件链',
    `token_usage`     JSON                  DEFAULT NULL COMMENT 'Token 用量 {prompt, completion, total}',
    `duration_ms`     INT          NOT NULL DEFAULT 0 COMMENT '响应耗时（毫秒）',
    `created_at`      DATETIME              DEFAULT NULL COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_xhl_ai_chat_msg_sid` (`conversation_id`, `created_at`),
    KEY `idx_xhl_ai_chat_msg_ct`  (`created_at`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 AI 对话消息';

-- ────────────────────────────────────────
-- 菜单（让 RuoYi 前端能看到入口）
-- ────────────────────────────────────────
-- 父菜单
INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES ('XHL AI 运营', 0, 100, 'xhl', null, 1, 0, 'M', '0', '0', '', 'guide', 'admin', NOW(), '馨乐惠 AI 运营目录');

SET @xhlParentId = (SELECT menu_id FROM sys_menu WHERE menu_name = 'XHL AI 运营' LIMIT 1);

-- AI 对话日志
INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES ('AI 对话日志', @xhlParentId, 1, 'chatLog', 'xhl/ai/chatLog/index', 1, 0, 'C', '0', '0', 'xhl:ai:chat:list', 'log', 'admin', NOW(), '查看用户 AI 对话');

-- 按钮
INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES ('AI 对话查询', @xhlParentId, 2, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:chat:query', '#', 'admin', NOW(), '');

INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES ('AI 对话删除', @xhlParentId, 3, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:chat:remove', '#', 'admin', NOW(), '');

INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES ('AI 对话总览', @xhlParentId, 4, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:chat:overview', '#', 'admin', NOW(), '');

-- 给超管 + 运营 角色授权
INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 1, menu_id FROM sys_menu WHERE menu_name IN ('XHL AI 运营', 'AI 对话日志', 'AI 对话查询', 'AI 对话删除', 'AI 对话总览');

-- 验证
SELECT menu_id, menu_name, perms FROM sys_menu WHERE menu_name LIKE '%XHL%' OR menu_name LIKE '%AI 对话%' ORDER BY parent_id, order_num;
