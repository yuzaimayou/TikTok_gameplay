import asyncio
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import config
from services.queue_worker import queue_worker
from services.tiktok_service import run_tiktok_listener
from web.routes import router

# Đảm bảo thư mục web/static tồn tại trước khi mount
config.STATIC_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    tiktok_task = asyncio.create_task(run_tiktok_listener())
    worker_task = asyncio.create_task(queue_worker())
    yield
    tiktok_task.cancel()
    worker_task.cancel()
    await asyncio.gather(tiktok_task, worker_task, return_exceptions=True)


app = FastAPI(title="TikTok Live Love Bot", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)