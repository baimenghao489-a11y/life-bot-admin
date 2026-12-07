-- ============================================
-- 馨乐惠 商品知识库管理 — 初始化 SQL
-- 用法：Get-Content xhl_product.sql -Raw | docker exec -i ruoyi-mysql mysql -uroot -p
-- ============================================

USE ruoyi-fastapi;
SET NAMES utf8mb4;

DROP TABLE IF EXISTS `xhl_product`;

CREATE TABLE `xhl_product` (
    `id`              BIGINT        NOT NULL AUTO_INCREMENT COMMENT '主键',
    `sku_id`          VARCHAR(64)   NOT NULL DEFAULT '' COMMENT '商品 SKU（关联 PG 端 product 表）',
    `name`            VARCHAR(256)  NOT NULL DEFAULT '' COMMENT '商品名',
    `brand`           VARCHAR(128)           DEFAULT NULL COMMENT '品牌',
    `category`        VARCHAR(64)            DEFAULT NULL COMMENT '品类（一级）',
    `sub_category`    VARCHAR(64)            DEFAULT NULL COMMENT '品类（二级）',
    `price`           DECIMAL(10,2)          DEFAULT NULL COMMENT '价格（元）',
    `original_price`  DECIMAL(10,2)          DEFAULT NULL COMMENT '原价',
    `image_url`       VARCHAR(512)           DEFAULT NULL COMMENT '主图 URL',
    `description`     TEXT                   DEFAULT NULL COMMENT '描述',
    `tags`            VARCHAR(512)           DEFAULT NULL COMMENT '标签（逗号分隔）',
    `target_audience` VARCHAR(128)           DEFAULT NULL COMMENT '目标人群（银发/中年/通用）',
    `status`          TINYINT       NOT NULL DEFAULT 1 COMMENT '0=下架 1=上架',
    `is_featured`     TINYINT       NOT NULL DEFAULT 0 COMMENT '是否精选',
    `vector_synced_at` DATETIME               DEFAULT NULL COMMENT '最后一次同步到向量库的时间',
    `vector_sync_status` TINYINT     NOT NULL DEFAULT 0 COMMENT '0=未同步 1=同步中 2=已同步 3=失败',
    `view_count`      INT           NOT NULL DEFAULT 0 COMMENT '浏览次数',
    `recommend_count` INT           NOT NULL DEFAULT 0 COMMENT '被 AI 推荐次数',
    `created_at`      DATETIME               DEFAULT NULL COMMENT '创建时间',
    `updated_at`      DATETIME               DEFAULT NULL COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `idx_xhl_product_sku` (`sku_id`),
    KEY `idx_xhl_product_cat` (`category`, `sub_category`),
    KEY `idx_xhl_product_status` (`status`),
    KEY `idx_xhl_product_sync` (`vector_sync_status`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '馨乐惠 商品知识库';

-- 菜单：XHL AI 运营 → 商品管理
SET @xhlParentId = (SELECT menu_id FROM sys_menu WHERE menu_name = 'XHL AI 运营' LIMIT 1);

INSERT IGNORE INTO sys_menu (menu_name, parent_id, order_num, path, component, is_frame, is_cache, menu_type, visible, status, perms, icon, create_by, create_time, remark)
VALUES
  ('商品管理', @xhlParentId, 3, 'product', 'xhl/ai/product/index', 1, 0, 'C', '0', '0', 'xhl:ai:product:list', 'goods', 'admin', NOW(), '商品知识库管理'),
  ('商品新增', @xhlParentId, 6, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:product:add', '#', 'admin', NOW(), ''),
  ('商品编辑', @xhlParentId, 7, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:product:edit', '#', 'admin', NOW(), ''),
  ('商品删除', @xhlParentId, 8, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:product:remove', '#', 'admin', NOW(), ''),
  ('商品同步', @xhlParentId, 9, '#', '', 1, 0, 'F', '0', '0', 'xhl:ai:product:sync', '#', 'admin', NOW(), '');

-- 授权
INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 1, menu_id FROM sys_menu WHERE menu_name IN ('商品管理','商品新增','商品编辑','商品删除','商品同步');

INSERT IGNORE INTO sys_role_menu (role_id, menu_id)
SELECT 2, m.menu_id FROM sys_menu m
INNER JOIN sys_role r ON r.role_id = 2
WHERE m.menu_name IN ('商品管理','商品新增','商品编辑','商品删除','商品同步');

-- 验证
SELECT menu_id, menu_name, perms, menu_type FROM sys_menu
WHERE menu_name LIKE '%商品%' ORDER BY parent_id, order_num;
