import sys
from pathlib import Path
from contextlib import asynccontextmanager

ROOT_DIR = Path(__file__).resolve().parent
sys.path.append(str(ROOT_DIR.parent))

from fastapi import FastAPI
from fastapi_limiter import FastAPILimiter
import redis.asyncio as redis
from starlette.middleware.sessions import SessionMiddleware

from pdd_app.db.config import SECRET_KEY
from pdd_app.api.endpoints import auth, user
from pdd_app.api.endpoints.predict import predict_router


async def init_redis():
    return redis.Redis.from_url(
        "redis://redis:6379",
        encoding="utf-8",
        decode_responses=True
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_conn = await init_redis()
    await FastAPILimiter.init(redis_conn)
    yield
    await redis_conn.close()


# ⚠️ ИМЯ ПЕРЕМЕННОЙ ДОЛЖНО БЫТЬ app
app = FastAPI(title="PDD API", lifespan=lifespan)

app.include_router(auth.auth_router)
app.include_router(user.user_router)
app.include_router(predict_router)

app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
