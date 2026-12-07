-- ============================================
-- 馨乐惠 用户标签看板 — 初始化 SQL
-- 用法：Get-Content xhl_user_tag.sql -Raw | docker exec -i ruoyi-mysql mysql -uroot -p
-- ============================================

USE ruoyi-fastapi;
SET NAMES utf8mb4;

DROP TABLE IF EXISTS `xhl_user_tag_rel`;
DROP TABLE IF EXISTS `xhl_user_tag`;

CREATE TABLE `xhl_user_tag` (
    `id`            BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `name`          VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '标签名',
    `color`         VARCHAR(16)  NOT NULL DEFAULT '#409EFF' COMMENT '标签颜色（Element 色）',
    `category`      VARCHAR(32)           DEFAULT 'user' COMMENT '分类 user/health/interest/lifestyle',
    `description`   VARCHAR(256)          DEFAULT NULL COMMENT '说明',
    `is_system`     TINYINT      NOT NULL DEFAULT 0 COMMENT '是否系统预设',
    `created_at`    DATETIME              DEFAULT NULL COMMENT '创建时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `idx_xhl_user_tag_name` (`name`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 用户标签定义';

CREATE TABLE `xhl_user_tag_rel` (
    `id`            BIGINT       NOT NULL AUTO_INCREMENT COMMENT '主键',
    `user_id`       VARCHAR(64)  NOT NULL DEFAULT '' COMMENT '用户ID',
    `tag_id`        BIGINT       NOT NULL DEFAULT 0 COMMENT '标签ID',
    `source`        VARCHAR(32)  NOT NULL DEFAULT 'manual' COMMENT '来源 manual/auto/ai',
    `confidence`    DECIMAL(3,2) NOT NULL DEFAULT 1.00 COMMENT 'AI 打标置信度 0-1',
    `created_at`    DATETIME              DEFAULT NULL COMMENT '打标时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `idx_xhl_user_tag_rel` (`user_id`, `tag_id`),
    KEY `idx_xhl_user_tag_rel_tag` (`tag_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 用户-标签关联';

-- 系统预设标签
INSERT IGNORE INTO `xhl_user_tag` (name, color, category, description, is_system, created_at) VALUES
  ('高血压', '#F56C6C', 'health', '高血压患者', 1, NOW()),
  ('糖尿病', '#F56C6C', 'health', '糖尿病患者', 1, NOW()),
  ('骨质疏松', '#E6A23C', 'health', '骨质疏松患者', 1, NOW()),
  ('关节不好', '#E6A23C', 'health', '关节问题', 1, NOW()),
  ('睡眠差', '#909399', 'health', '睡眠质量差', 1, NOW()),
  ('价格敏感', '#67C23A', 'lifestyle', '对价格比较敏感', 1, NOW()),
  ('注重品质', '#67C23A', 'lifestyle', '更看重品质', 1, NOW()),
  ('银发族', '#409EFF', 'user', '60+ 老年人', 1, NOW()),
  ('中年', '#409EFF', 'user', '40-60 岁', 1, NOW()),
  ('子女代购', '#9B59B6', 'lifestyle', '帮父母买东西', 1, NOW()),
  ('补钙需求', '#E6A23C', 'interest', '关注补钙产品', 1, NOW()),
  ('降压需求', '#E6A23C', 'interest', '关注降压产品', 1, NOW());

-- 菜单：XHL AI 运营 → 用户标签
SET @xhlParentId = (SELECT menu_id FROM sys_menu WHERE menu_name = 'XHL AI 运营' LIMIT 1);

INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES
  ('用户标签', @xhlParentId, 4, 'userTag', 'xhl/ai/userTag/index', 1, 0, 'C', '0', '0', 'xhl:ai:userTag:list', 'user', 'admin', NOW(), '用户标签看板'),
  ('标签新增', @xhlParentId, 10, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:userTag:add', '#', 'admin', NOW(), ''),
  ('标签编辑', @xhlParentId, 11, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:userTag:edit', '#', 'admin', NOW(), ''),
  ('标签删除', @xhlParentId, 12, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:userTag:remove', '#', 'admin', NOW(), ''),
  ('自动打标', @xhlParentId, 13, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:userTag:autoTag', '#', 'admin', NOW(), '');

-- 授权
INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 1, menu_id FROM sys_menu WHERE menu_name IN ('用户标签','标签新增','标签编辑','标签删除','自动打标');

INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 2, m.menu_id FROM sys_menu m
INNER JOIN sys_role r ON r.role_id = 2
WHERE m.menu_name IN ('用户标签','标签新增','标签编辑','标签删除','自动打标');

-- 验证
SELECT menu_id, menu_name, perms, menu_type FROM sys_menu
WHERE menu_name LIKE '%标签%' OR menu_name = '用户标签' ORDER BY parent_id, order_num;
