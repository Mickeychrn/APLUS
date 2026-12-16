# APLUS

A 股日线量化选股与回测项目。目前提供简单工作台、FastAPI 后端和 PostgreSQL 连接基础。
页面展示真实服务状态和数据库状态；行情、选股和回测尚未实现。

服务器发布步骤见 [DEPLOY.md](DEPLOY.md)。页面通过 FastAPI 提供，无需安装 Node.js。

## 本地运行

### 日常启动

本机项目已创建 `.venv` 并安装依赖。在本地 Windows PowerShell 中执行：

```powershell
cd C:\lingyue\python\APLUS
.\.venv\Scripts\python.exe main.py
```

浏览器打开 **<http://127.0.0.1:8000/>** 即可查看页面。
启动期间保持终端打开，停止服务按 `Ctrl+C`。
如果提示端口 `8000` 被占用，先停止之前启动的 APLUS 进程再重新运行。

也可以在 PyCharm 中将项目解释器设置为
`C:\lingyue\python\APLUS\.venv\Scripts\python.exe`，然后右键运行根目录的 `main.py`。

### 首次安装与数据库配置

新环境使用 Python 3.11 或更高版本。在本地 Windows PowerShell 中执行：

```powershell
cd C:\lingyue\python\APLUS
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

项目已创建本地 `.env`，在 `DB_PASSWORD` 的单引号内填写数据库密码。
如果是新克隆的项目，先将 `.env.example` 复制为 `.env`。不要把真实密码提交到 Git。

默认连接公网 PostgreSQL：`122.152.215.53:5432`，数据库与用户均为 `aplus`。
服务器的 Docker 端口映射和云防火墙需要已允许本机访问。
若改用 SSH 隧道，调整 `.env` 为 `DB_HOST=127.0.0.1`、`DB_PORT=15432`。
配置修改后重启应用。系统环境变量优先于 `.env`。

```powershell
# 验证真实数据库连接，成功退出码为 0，失败为 1
.\.venv\Scripts\python.exe main.py --check-db

# 启动页面和后端
.\.venv\Scripts\python.exe main.py
```

启动后访问：

- 首页：<http://127.0.0.1:8000/>
- 接口文档：<http://127.0.0.1:8000/docs>
- 服务健康检查：<http://127.0.0.1:8000/health>
- 数据库连接检查：<http://127.0.0.1:8000/health/db>

数据库检查成功返回数据库名称与 PostgreSQL 版本；配置或连接失败返回 HTTP 503。
启动与连接检查不会创建表、修改数据库或写入业务数据。
后端默认仅监听本机地址。

## 代码结构

```text
app/
  static/         # 首页、样式与浏览器脚本
  config.py       # .env 配置读取与校验
  database.py     # SQLAlchemy 连接池、会话依赖、连接检查
  main.py         # FastAPI 应用
main.py           # 本地启动和数据库连接检查命令
Dockerfile        # 页面与后端共同打包
compose.app.yaml  # 服务器现有数据库的应用部署扩展
scripts/package.py # 生成 dist/aplus-release.tar.gz
```

后续业务接口可通过 `Depends(get_session)` 获取数据库会话，写入时显式调用 `session.commit()`。
