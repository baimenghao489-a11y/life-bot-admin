# life-bot-admin

> life-bot 配套管理后台 —— 基于 [RuoYi-Vue3-FastAPI](https://github.com/insistence/RuoYi-Vue3-FastAPI) 改造

`life-bot` 是一款 AI 生活顾问 uniApp,本仓库是它的**后台管理系统**。
提供对话日志、用户记忆、Token 用量、商品库等运营数据的可视化与人工干预能力。

---

## 关联项目

| 项目 | 说明 | 仓库 |
|---|---|---|
| **life-bot** | uniApp 端(用户使用的 AI 生活顾问) | https://gitee.com/today122/life-bot |
| **life-bot-admin** | 后台管理系统(本仓库) | https://gitee.com/today122/life-bot-admin |

---

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python ≥ 3.10 / FastAPI / SQLAlchemy 2.0 / Pydantic v2 / Alembic |
| 前端 | Vue 3 / Element Plus / Vite / Pinia / Vue Router |
| 数据库 | MySQL ≥ 5.7 或 PostgreSQL ≥ 14 |
| 缓存 | Redis ≥ 6.2 |
| 鉴权 | OAuth2 + JWT(HS256) |
| 任务调度 | APScheduler(系统内置) |
| 移动端 | uni-app + Vue 3(随框架保留,本项目未深度使用) |
| 基础框架 | [RuoYi-Vue3-FastAPI v1.9.0](https://github.com/insistence/RuoYi-Vue3-FastAPI) |

---

## 项目结构

```
RuoYi-Vue3-FastAPI/
├── ruoyi-fastapi-backend/                # 后端 FastAPI 服务
│   ├── module_admin/                     # 系统管理(用户/角色/菜单/部门/字典等)
│   ├── module_ai/                        # AI 对话基础能力(预留)
│   ├── module_generator/                 # 代码生成器
│   ├── module_task/                      # 定时任务
│   ├── module_xhl_ai_ops/                # ⭐ xhl 业务模块(本项目核心)
│   │   ├── controller/                   #   - API 路由
│   │   ├── service/                      #   - 业务逻辑
│   │   ├── dao/                          #   - 数据访问
│   │   ├── entity/do/                    #   - ORM 实体
│   │   ├── entity/vo/                    #   - 视图对象
│   │   └── engine/                       #   - PostgreSQL 引擎
│   ├── sql/                              # SQL 脚本
│   │   ├── xhl_ai_chat_log.sql
│   │   ├── xhl_ai_token_usage.sql
│   │   ├── xhl_dashboard.sql
│   │   ├── xhl_product.sql
│   │   ├── xhl_user_memory.sql
│   │   ├── xhl_user_tag.sql
│   │   └── run_all.ps1                   # 一键初始化脚本(PowerShell)
│   ├── alembic/                          # RuoYi 基础表迁移
│   ├── app.py                            # 启动入口
│   ├── requirements.txt
│   └── .env.dev / .env.prod / .env.dockermy / .env.dockerpg
│
├── ruoyi-fastapi-frontend/               # 后台管理前端
│   ├── src/
│   │   ├── api/xhl/                      # ⭐ xhl API 封装
│   │   │   ├── chatLog.js
│   │   │   ├── tokenUsage.js
│   │   │   ├── dashboard.js
│   │   │   ├── product.js
│   │   │   ├── userMemory.js
│   │   │   └── userTag.js
│   │   └── views/xhl/ai/                 # ⭐ xhl 管理页面
│   │       ├── chatLog/
│   │       ├── tokenUsage/
│   │       ├── dashboard/
│   │       ├── product/
│   │       ├── userMemory/
│   │       └── userTag/
│   └── vite.config.js
│
├── ruoyi-fastapi-app/                    # 移动端 uni-app(随框架保留)
├── ruoyi-fastapi-test/                   # Playwright 端到端测试
│
├── docker-compose.my.yml                 # MySQL 变体一键启动
├── docker-compose.pg.yml                 # PostgreSQL 变体一键启动
├── LICENSE
└── README.md
```

---

## xhl_ai_ops 业务模块

| 模块 | 后端 | 前端页面 | 功能 |
|---|---|---|---|
| **对话日志** | `xhl_ai_chat_log` | `views/xhl/ai/chatLog` | 用户与 AI 的全部对话,支持按用户/会话检索与回看 |
| **Token 用量** | `xhl_ai_token_usage` | `views/xhl/ai/tokenUsage` | 按用户/会话/日 统计 token 消耗与费用估算 |
| **运营 Dashboard** | `xhl_dashboard` | `views/xhl/ai/dashboard` | 首页聚合指标(DAU/对话量/费用/Top 商品) |
| **商品管理** | `xhl_product` | `views/xhl/ai/product` | 同步 life-bot 商品库,支持上下架与编辑 |
| **用户记忆** | `xhl_user_memory` | `views/xhl/ai/userMemory` | AI 摘要的长期用户记忆,支持人工修正 |
| **用户标签** | `xhl_user_tag` | `views/xhl/ai/userTag` | 用户分层与画像标签,支持手动打标 |

---

## 快速开始

### 0. 准备环境

- Python ≥ 3.10
- Node.js ≥ 18
- MySQL ≥ 5.7(或 PostgreSQL ≥ 14)
- Redis ≥ 6.2

### 1. 启动中间件(Docker 方式)

```bash
cd ruoyi-fastapi-backend
docker-compose -f ../docker-compose.my.yml up -d
# 或 PG 版本:docker-compose -f ../docker-compose.pg.yml up -d
```

或使用本地已装好的 MySQL/Redis,跳过此步。

### 2. 初始化数据库

```bash
# 1) 创建数据库
mysql -uroot -p
> CREATE DATABASE ruoyi_fastapi DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;
> exit

# 2) 跑 RuoYi 基础表迁移(在 backend 目录)
cd ruoyi-fastapi-backend
alembic upgrade head

# 3) 跑 xhl 业务表(PowerShell)
pwsh sql/run_all.ps1
# 或手动:
mysql -uroot -p ruoyi_fastapi < sql/xhl_ai_chat_log.sql
mysql -uroot -p ruoyi_fastapi < sql/xhl_ai_token_usage.sql
mysql -uroot -p ruoyi_fastapi < sql/xhl_dashboard.sql
mysql -uroot -p ruoyi_fastapi < sql/xhl_product.sql
mysql -uroot -p ruoyi_fastapi < sql/xhl_user_memory.sql
mysql -uroot -p ruoyi_fastapi < sql/xhl_user_tag.sql
```

### 3. 配置环境变量

```bash
cd ruoyi-fastapi-backend
cp .env.dev .env       # 开发环境
# 编辑 .env,改 DB_PASSWORD / REDIS_PASSWORD / JWT_SECRET_KEY
```

### 4. 启动后端

```bash
cd ruoyi-fastapi-backend
pip install -r requirements.txt
python app.py
# 监听 http://0.0.0.0:9099
# Swagger: http://localhost:9099/dev-api/docs
```

### 5. 启动前端

```bash
cd ruoyi-fastapi-frontend
npm install
npm run dev
# 监听 http://localhost:80
```

默认账号:`admin` / `admin123`(首次登录后请改密)

---

## 与 life-bot uniApp 的数据流

```
┌─────────────────────┐  SSE 对话 / 鉴权    ┌──────────────────────┐
│  life-bot uniApp    │ ──────────────────► │  life-bot 后端       │
│  (用户使用)         │                     │  (uniApp 项目的后端) │
└─────────────────────┘                     └──────────┬───────────┘
                                                        │ 双写
                                                        │ ruoyi_writer
                                                        │ (会话/消息/token)
                                                        ▼
                                            ┌──────────────────────┐
                                            │  RuoYi MySQL         │
                                            │  xhl_* 表            │
                                            └──────────┬───────────┘
                                                       │ 读
                                                       ▼
                                            ┌──────────────────────┐
                                            │  本后台              │
                                            │  (本仓库)            │
                                            │  src/views/xhl/ai/   │
                                            └──────────────────────┘
```

具体来说,life-bot 后端在每次对话时调用:
- `ruoyi_writer.upsert_session()` —— 新建/更新会话
- `ruoyi_writer.insert_message()` —— 落 user / assistant 消息
- `ruoyi_writer.increment_message_count()` —— 更新消息计数

具体配置见 life-bot 仓库的 `backend/app/services/ruoyi_writer.py`。

---

## 关键约定

- **RuoYi 默认 admin 模块**(用户/角色/菜单/部门/字典等)保持原样,仅做了少量兼容性 fix
- **新增的 xhl 模块**遵循 RuoYi 的 `module_xxx/controller|service|dao|entity` 分层结构
- **SQL 脚本**全部用 MySQL 方言,如需 PG 请自行调整字段类型(`AUTO_INCREMENT` → `SERIAL` 等)
- **不要在生产环境使用** `.env.dev` / `.env.prod` 中的默认 JWT_SECRET,务必在 `.env` 中覆盖

---

## 致谢

- [RuoYi-Vue3-FastAPI](https://github.com/insistence/RuoYi-Vue3-FastAPI) — 基础框架
- [RuoYi-Vue3](https://gitee.com/y_project/RuoYi-Vue3) — 前端模板
- [Element Plus](https://element-plus.org/) — 前端组件库
- [FastAPI](https://fastapi.tiangolo.com/) — 后端框架

---

## 许可

基于 MIT 协议开源,详见 [LICENSE](LICENSE)。
