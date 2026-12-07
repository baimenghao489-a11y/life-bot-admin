# life-bot-admin — 本地开发启动指南

> 配套前端: [life-bot](https://gitee.com/today122/life-bot) —— uniApp 端 AI 生活顾问
>
> 数据流:life-bot → RuoYi MySQL(xhl_* 表)→ 本后台可视化

**TL;DR**:

```
docker-compose -f docker-compose.my.yml up -d
pwsh .\ruoyi-fastapi-backend\sql\run_all.ps1
cd ruoyi-fastapi-backend; pip install -r requirements.txt; python app.py
cd ruoyi-fastapi-frontend; npm install; npm run dev
# 登录:http://localhost → admin / admin123
```

> 详见下方各小节
>
> **关于密码**:本文中所有 MySQL / PostgreSQL / Redis 的账号密码都是 **RuoYi 模板自带的 dev 默认值**,详见各 `docker-compose.*.yml` 文件中的 `*_PASSWORD` 环境变量。本地开发用即可,**生产部署务必覆盖**。

---

## 一、准备环境

| 工具 | 版本要求 | 用途 |
|---|---|---|
| Python | ≥ 3.10 | 后端 |
| Node.js | ≥ 18 | 前端 |
| Docker Desktop | 最新 | 起 MySQL/PG + Redis(推荐) |
| MySQL | ≥ 5.7(若不跑 Docker) | 数据库 |
| PostgreSQL | ≥ 14(若不跑 Docker) | 数据库(替代 MySQL) |
| Redis | ≥ 6.2(若不跑 Docker) | 缓存 |

不装 Docker 也行,见 §五「无 Docker 启动」。

---

## 二、目录速查

```
D:\ai\code\RuoYi-Vue3-FastAPI\
├── ruoyi-fastapi-backend\             # 后端
│   ├── app.py                         # 启动入口 → python app.py
│   ├── requirements.txt
│   ├── module_admin\                  # RuoYi 系统管理
│   ├── module_xhl_ai_ops\             # xhl 业务模块
│   ├── sql\
│   │   ├── ruoyi-fastapi.sql          # RuoYi 基础表(随 MySQL 容器 init)
│   │   ├── ruoyi-fastapi-pg.sql       # RuoYi 基础表(PG 版)
│   │   ├── xhl_ai_chat_log.sql        # xhl 业务表(6 张)
│   │   ├── xhl_ai_token_usage.sql
│   │   ├── xhl_dashboard.sql
│   │   ├── xhl_product.sql
│   │   ├── xhl_user_memory.sql
│   │   ├── xhl_user_tag.sql
│   │   └── run_all.ps1                # 一键跑 xhl 业务表
│   └── .env.dev / .env.prod / .env.dockermy / .env.dockerpg
├── ruoyi-fastapi-frontend\            # 前端
│   ├── src\api\xhl\                   # xhl API 封装
│   └── src\views\xhl\ai\              # xhl 管理页面
├── docker-compose.my.yml              # MySQL + Redis + backend
├── docker-compose.pg.yml              # PG + Redis + backend
└── DEV.md                             # ← 当前文档
```

---

## 三、推荐启动:MySQL + Docker(开发 90% 场景)

### 1. 起中间件 + 后端

```powershell
cd D:\ai\code\RuoYi-Vue3-FastAPI
docker-compose -f docker-compose.my.yml up -d
```

会拉起 3 个容器(端口映射和默认密码见 `docker-compose.my.yml`):

| 容器 | 端口映射(默认) | 凭据 |
|---|---|---|
| `ruoyi-mysql` | `13306:3306` | 容器内 `MYSQL_ROOT_PASSWORD` 环境变量 |
| `ruoyi-redis` | `16379:6379` | 无密码(开发) |
| `ruoyi-backend-my` | `19099:9099` | Swagger → `http://localhost:19099/dev-api/docs` |

MySQL 容器**首次启动自动跑** `ruoyi-fastapi.sql`(RuoYi 基础表,含 admin 用户、菜单、字典、权限等),约 30s。

### 2. 跑 xhl 业务表

```powershell
pwsh .\ruoyi-fastapi-backend\sql\run_all.ps1
```

会跑 5 个 xhl SQL(注意:脚本里漏了 `xhl_ai_chat_log.sql`,见下),并在最后查一次菜单验证。

**手动补跑 chat_log 表**:

```powershell
docker exec -i ruoyi-mysql mysql -uroot -proot ruoyi-fastapi < ruoyi-fastapi-backend\sql\xhl_ai_chat_log.sql
```

### 3. 起前端(另开终端)

```powershell
cd D:\ai\code\RuoYi-Vue3-FastAPI\ruoyi-fastapi-frontend
npm install
npm run dev
```

→ 浏览器打开 `http://localhost`(注意是 80 端口,不是 8080)

### 4. 登录

| 字段 | 值 |
|---|---|
| URL | http://localhost |
| 用户名 | `admin` |
| 密码 | `admin123`(RuoYi 默认) |

登录后左侧菜单应能看到 **「XHL AI 运营」** 一级菜单(6 个子页面:监控看板 / AI 对话日志 / Token 用量 / 商品管理 / 用户标签 / 用户记忆)。

---

## 四、替代方案 A:PostgreSQL + Docker

适用场景:life-bot uniApp 后端用的是 PG(端口 5433),想让 life-bot-admin 也连 PG,保持一致。

```powershell
cd D:\ai\code\RuoYi-Vue3-FastAPI
docker-compose -f docker-compose.pg.yml up -d
```

容器(端口映射和默认密码见 `docker-compose.pg.yml`):

| 容器 | 端口映射(默认) | 凭据 |
|---|---|---|
| `ruoyi-pg` | `15432:5432` | 容器内 `POSTGRES_PASSWORD` 环境变量 |
| `ruoyi-redis` | `16379:6379` | 无密码 |
| `ruoyi-backend-pg` | `19099:9099` | Swagger → `http://localhost:19099/docker-api/docs` |
| `ruoyi-frontend` | `12580:80` | ← 这个 compose 自带前端 nginx 容器 |

PG 容器**首次启动自动跑** `ruoyi-fastapi-pg.sql`(PG 方言的 RuoYi 基础表)。

**注意**:**xhl 业务表都是 MySQL 方言**,PG 版本需自行把 `AUTO_INCREMENT` 改成 `SERIAL`、`INT` 改成 `INTEGER`、反引号改为双引号。建议 PG 路线先用空库 + 手动改写 xhl SQL,或干脆用 MySQL 版本。

---

## 五、替代方案 B:无 Docker(本地已装 MySQL/Redis)

适用场景:不想用 Docker,本机已装 MySQL + Redis。

```powershell
# 1. 确认 MySQL 已起
mysql -uroot -p
> CREATE DATABASE ruoyi_fastapi DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;
> exit

# 2. 跑 RuoYi 基础表
mysql -uroot -p ruoyi_fastapi < ruoyi-fastapi-backend\sql\ruoyi-fastapi.sql

# 3. 跑 xhl 业务表(同 §三.2)

# 4. 配 .env
cd ruoyi-fastapi-backend
cp .env.dev .env
# 编辑 .env:DB_PASSWORD / REDIS_PASSWORD 改成本机的

# 5. 起后端
pip install -r requirements.txt
python app.py
# → http://localhost:9099

# 6. 另开终端,起前端(同 §三.3)
cd ..\ruoyi-fastapi-frontend
npm install
npm run dev
```

---

## 六、几个 .env 的区别

| 文件 | 场景 | DB_HOST | 端口 |
|---|---|---|---|
| `.env.dev` | 本机裸跑后端 | `127.0.0.1` | 9099 |
| `.env.prod` | 本机生产环境 | `127.0.0.1` | 9099 |
| `.env.dockermy` | 后端跑在 MySQL 容器内 | `ruoyi-mysql` | 9099 |
| `.env.dockerpg` | 后端跑在 PG 容器内 | `ruoyi-pg` | 9099 |

> **关键**:`.env.dockermy` 和 `.env.dockerpg` 是给**容器内**后端用的,`DB_HOST` 写的是 docker service 名。
> 如果你用 `docker-compose up -d` 拉起后端,后端进程在容器内,**就用这俩**。
> 如果你用 `python app.py` 在本机跑后端,**就用 `.env.dev`**。

---

## 七、验证清单

启动完成后,逐项确认:

```powershell
# 1) 后端能响应
curl http://localhost:9099/dev-api/api/v1/health

# 2) Swagger 文档可见
start http://localhost:9099/dev-api/docs

# 3) 前端能打开
start http://localhost

# 4) 登录后菜单有「XHL AI 运营」

# 5) xhl 表已建
docker exec -i ruoyi-mysql mysql -uroot -proot ruoyi-fastapi -e "SHOW TABLES LIKE 'xhl_%';"

# 6) 菜单权限已注入
docker exec -i ruoyi-mysql mysql -uroot -proot ruoyi-fastapi -e "SELECT menu_name FROM sys_menu WHERE menu_name LIKE '%XHL%' OR menu_name LIKE '%AI%';"
```

---

## 八、常见问题

### Q: docker-compose 启动后 `ruoyi-mysql` 一直 restart

**原因**:端口 `13306` 被占用(本机已有 MySQL)。

**修法**:
```powershell
netstat -ano | findstr :13306
# 改 docker-compose.my.yml 里 mysql 的 ports 映射,比如改成 23306:3306
# 同时改 .env.dockermy 里 DB_PORT=23306(如果用容器内后端)
# 或者直接关掉本机 MySQL 服务
```

### Q: Swagger 文档能开,但登录报「用户名/密码错误」

**原因**:`ruoyi-fastapi.sql` 没正常 init(可能是 MySQL 字符集问题,或容器卷有残留)。

**修法**:
```powershell
docker-compose -f docker-compose.my.yml down -v
docker-compose -f docker-compose.my.yml up -d
# 等 30s,重新跑 §三.2
```

### Q: 前端 npm install 慢 / 失败

**修法**:换淘宝源
```powershell
npm config set registry https://registry.npmmirror.com
npm install
```

### Q: 前端登录后 401

**修法**:
1. 看 F12 Network,确认请求打到 `http://localhost:9099/dev-api/...`
2. 看后端日志,有没有 CORS / 路由未注册报错
3. 清浏览器 cookie + localStorage 重试

### Q: 菜单里看不到「XHL AI 运营」

**修法**:`ruoyi-fastapi.sql` 里的菜单 SQL 可能没执行到,或 admin 用户没被分配。手动重跑:

```powershell
docker exec -i ruoyi-mysql mysql -uroot -proot ruoyi-fastapi < ruoyi-fastapi-backend\sql\xhl_ai_chat_log.sql
# 再登出/登录,刷新页面
```

如果还看不到,直接给 admin 用户赋权:
```sql
UPDATE sys_role_menu SET role_id = 1 WHERE menu_id IN (
  SELECT menu_id FROM sys_menu WHERE menu_name LIKE '%XHL%' OR menu_name LIKE '%AI%'
);
```

### Q: 想加新的菜单/按钮权限

去 `ruoyi-fastapi-backend/sql/xhl_*.sql` 里找对应文件加 INSERT,或在 admin UI 的「系统管理 → 菜单管理」里加。

### Q: JWT 密钥 / DB 密码要换

`backend/.env.dev`(或对应 .env)里的 `JWT_SECRET_KEY` / `DB_PASSWORD` / `REDIS_PASSWORD` 直接改。生产部署务必覆盖,不要用默认。

---

## 九、与 life-bot uniApp 联调

让 life-bot 后端把数据双写到本后台的 RuoYi MySQL:

1. **确认 life-bot 后端能连上 RuoYi MySQL**:
   - MySQL 容器跑起来后,本机访问 `127.0.0.1:13306`(Docker 映射端口,见 `docker-compose.my.yml`)
   - life-bot 的 `backend/env.yaml` 配 `ruoyi_db` 块(密码对应 MySQL 容器内 `MYSQL_ROOT_PASSWORD`):
     ```yaml
     ruoyi_db:
       host: "127.0.0.1"
       port: 13306
       user: "root"
       password: "<对应 docker-compose 里的密码>"
       database: "ruoyi-fastapi"
       enabled: true
     ```

2. **触发一次对话**:用 life-bot 端随便发个消息

3. **后台验证**:
   - 「AI 对话日志」页面应能查到这次对话
   - 「Token 用量」页面应能查到用量统计
   - 「监控看板」页面应有累计数据

如果看不到数据:
- 看 life-bot 后端日志,有无 `RuoYi 双写` 字样
- Docker 容器内 MySQL 是不是和外网不通(默认是通的,只防外部)
- xhl 表是否都建好了(§七.5)

---

## 十、命令速查

```powershell
# 起
docker-compose -f docker-compose.my.yml up -d
pwsh .\ruoyi-fastapi-backend\sql\run_all.ps1
cd ruoyi-fastapi-backend; pip install -r requirements.txt; python app.py
cd ruoyi-fastapi-frontend; npm install; npm run dev

# 停
docker-compose -f docker-compose.my.yml stop
# 或全删(含数据)
docker-compose -f docker-compose.my.yml down -v

# 查日志
docker logs -f ruoyi-mysql
docker logs -f ruoyi-redis
docker logs -f ruoyi-backend-my

# 进 MySQL
docker exec -it ruoyi-mysql mysql -uroot -proot ruoyi-fastapi
```
