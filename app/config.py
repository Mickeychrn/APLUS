"""从项目根目录 .env 或系统环境变量读取数据库配置。"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class DatabaseConfigurationError(ValueError):
    """数据库配置缺失或无效。"""


@dataclass(frozen=True)
class DatabaseSettings:
    host: str
    port: int
    name: str
    user: str
    password: str = field(repr=False)


def load_database_settings() -> DatabaseSettings:
    # 系统环境变量优先，且不依赖启动时的工作目录。
    load_dotenv(PROJECT_ROOT / ".env", override=False)
    values = {
        name: os.getenv(name, "")
        for name in ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")
    }
    missing = [name for name, value in values.items() if not value.strip()]
    if missing:
        raise DatabaseConfigurationError(
            "请在项目根目录 .env 中填写：" + ", ".join(missing)
        )
    try:
        port = int(os.getenv("DB_PORT", "5432"))
    except ValueError:
        raise DatabaseConfigurationError("DB_PORT 必须是 1 到 65535 的整数") from None
    if not 1 <= port <= 65535:
        raise DatabaseConfigurationError("DB_PORT 必须是 1 到 65535 的整数")
    return DatabaseSettings(
        host=values["DB_HOST"].strip(),
        port=port,
        name=values["DB_NAME"].strip(),
        user=values["DB_USER"].strip(),
        password=values["DB_PASSWORD"],
    )
