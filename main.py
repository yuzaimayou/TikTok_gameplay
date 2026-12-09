import asyncio
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import config
from services.queue_worker import queue_worker
from services.tiktok_service import tiktok_manager
from web.routes import router

config.STATIC_DIR.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await tiktok_manager.connect()
    worker_task = asyncio.create_task(queue_worker())
    yield
    await tiktok_manager.stop()
    worker_task.cancel()
    await asyncio.gather(worker_task, return_exceptions=True)


app = FastAPI(title="TikTok Live Love Bot", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)