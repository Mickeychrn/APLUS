# 发布到现有 Ubuntu 服务器

本发布包包含页面、Python 后端和 Docker 构建文件，是源码部署包，不是预构建镜像。
服务器构建时仍需下载 Python 基础镜像与 Python 依赖。

前提：已按之前步骤在 `~/aplus/compose.yaml` 部署 PostgreSQL，服务名为 `db`，
具有 `pg_isready` 健康检查，且 `~/aplus/.env` 中保留创建数据库时的 `POSTGRES_PASSWORD`。
数据库名和用户名均为 `aplus`。如果已改过，在 `compose.app.yaml` 中同步调整。

## 1. 本地打包与上传

在本地 Windows PowerShell、项目目录执行：

```powershell
.\.venv\Scripts\python.exe scripts/package.py
scp .\dist\aplus-release.tar.gz ubuntu@122.152.215.53:~/
```

上传时使用服务器 SSH 登录密码；使用密钥的账号可给 `scp` 添加 `-i` 参数。

## 2. 服务器解压与发布

在服务器 SSH 终端执行：

```bash
cd ~/aplus
test -f compose.yaml && test -f .env
tar -xzf ~/aplus-release.tar.gz -C ~/aplus
sudo docker compose -f compose.yaml -f compose.app.yaml up -d --build --wait web
sudo docker compose -f compose.yaml -f compose.app.yaml ps
```

发布包不包含 `.env` 或 `compose.yaml`，不会覆盖现有数据库密码和基础 Compose 配置。
上述命令通过两个 Compose 文件新增 `web` 服务，连接同一 Compose 网络中的 `db:5432`。
不要执行 `docker compose down -v`，该操作会删除数据库数据卷。

## 3. 放行端口并访问

在腾讯云服务器防火墙或安全组中新增 TCP `8080` 入站规则。
个人使用时建议来源限定为自己的公网 IP `/32`。
页面当前无登录功能，选股、行情同步和回测模块尚未实现。

- 页面：<http://122.152.215.53:8080/>
- API 文档：<http://122.152.215.53:8080/docs>

可以在服务器本机先检查：

```bash
curl -f http://127.0.0.1:8080/health
curl -f http://127.0.0.1:8080/health/db
```

页面中后端与数据库应显示正常。应用通过内部网络访问数据库，无需额外开放数据库公网端口。
如果密码错误，使用数据库当前真实密码修正服务器 `.env` 中的 `POSTGRES_PASSWORD`，
再执行发布命令重新创建 `web`。仅修改 `.env` 不会自动重设已有数据库密码。

## 日志与更新

```bash
cd ~/aplus
sudo docker compose -f compose.yaml -f compose.app.yaml logs --tail=100 web
```

更新时重新打包、上传、解压，再执行相同发布命令即可。
