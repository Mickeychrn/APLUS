"""PostgreSQL 连接池与数据库会话。"""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.orm import Session

from app.config import load_database_settings


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    settings = load_database_settings()
    # 分字段构建 URL，密码中的 @、#、/ 等字符无需手动转义。
    url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.user,
        password=settings.password,
        host=settings.host,
        port=settings.port,
        database=settings.name,
    )
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_timeout=10,
        connect_args={"connect_timeout": 5, "application_name": "aplus"},
        hide_parameters=True,
    )


def get_session() -> Iterator[Session]:
    """供 FastAPI Depends 使用；写入操作由业务显式 commit。"""
    with Session(get_engine()) as session:
        yield session


def check_database() -> dict[str, str]:
    with get_engine().connect() as connection:
        row = connection.execute(
            text(
                "SELECT current_database() AS database, "
                "current_setting('server_version') AS server_version"
            )
        ).mappings().one()
        return {
            "status": "ok",
            "database": row["database"],
            "server_version": row["server_version"],
        }
