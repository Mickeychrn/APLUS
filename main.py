"""APLUS 服务入口：运行服务或检查 PostgreSQL 连接。"""

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="APLUS 量化选股后端")
    parser.add_argument("--check-db", action="store_true", help="检查数据库连接后退出")
    args = parser.parse_args()

    if args.check_db:
        from sqlalchemy.exc import SQLAlchemyError

        from app.config import DatabaseConfigurationError
        from app.database import check_database, get_engine

        try:
            result = check_database()
        except DatabaseConfigurationError as exc:
            print(f"配置错误：{exc}", file=sys.stderr)
            return 1
        except SQLAlchemyError:
            print(
                "数据库连接失败，请检查 .env 中的地址、账号和密码，"
                "以及服务器的 PostgreSQL 状态和防火墙规则。",
                file=sys.stderr,
            )
            return 1
        finally:
            if get_engine.cache_info().currsize:
                get_engine().dispose()
        print(
            f"数据库连接成功：{result['database']} "
            f"(PostgreSQL {result['server_version']})"
        )
        return 0

    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
