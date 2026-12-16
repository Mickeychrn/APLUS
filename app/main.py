"""FastAPI 应用与健康检查。"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError

from app.config import DatabaseConfigurationError
from app.database import check_database, get_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    if get_engine.cache_info().currsize:
        get_engine().dispose()


app = FastAPI(title="APLUS 量化选股平台", version="0.1.0", lifespan=lifespan)
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/health", tags=["健康检查"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/db", tags=["健康检查"], response_model=None)
def database_health():
    try:
        return check_database()
    except DatabaseConfigurationError:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "数据库配置不完整或无效"},
        )
    except SQLAlchemyError:
        # 不将驱动异常或连接凭证暴露到 HTTP 响应。
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "数据库连接失败"},
        )
