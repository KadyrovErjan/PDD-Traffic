from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi_limiter import FastAPILimiter
import redis.asyncio as redis
from starlette.middleware.sessions import SessionMiddleware

from pdd_app.db.config import SECRET_KEY
from pdd_app.api.endpoints import auth, user, QAapi
from pdd_app.api.endpoints import predict


async def init_redis():
    # ⚠️ В Docker НЕЛЬЗЯ localhost
    return redis.Redis.from_url(
        "redis://pdd_redis:6379",
        encoding="utf-8",
        decode_responses=True
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_conn = await init_redis()
    await FastAPILimiter.init(redis_conn)
    yield
    await redis_conn.close()


# ✅ КЛЮЧЕВОЙ МОМЕНТ
app = FastAPI(
    title="PDD API",
    lifespan=lifespan
)

app.include_router(auth.auth_router)
app.include_router(user.user_router)
app.include_router(QAapi.question_router)
app.include_router(predict.predict_router)

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY
)