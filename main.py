# BẮT BUỘC import config đầu tiên để gán PLAYWRIGHT_BROWSERS_PATH trước khi nạp Playwright
import config  # noqa: F401

import asyncio
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI

from services.browser_service import browser_worker
from services.tiktok_service import run_tiktok_listener
from web.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Khởi chạy 2 luồng nền khi server bắt đầu
    tiktok_task = asyncio.create_task(run_tiktok_listener())
    browser_task = asyncio.create_task(browser_worker())
    yield
    # Hủy luồng và đóng trình duyệt gọn gàng khi tắt server
    tiktok_task.cancel()
    browser_task.cancel()
    await asyncio.gather(tiktok_task, browser_task, return_exceptions=True)


app = FastAPI(title="TikTok Live Love Bot", lifespan=lifespan)
app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)