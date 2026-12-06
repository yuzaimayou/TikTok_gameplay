import time
from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from config import TEMPLATE_DIR
from state import app_state

router = APIRouter()


class ConfigUpdate(BaseModel):
    display_duration: float
    is_paused: bool


class TestItem(BaseModel):
    name1: str
    name2: str
    is_vip: bool = False


@router.get("/", response_class=HTMLResponse)
async def get_control_panel() -> str:
    html_file = TEMPLATE_DIR / "index.html"
    return html_file.read_text(encoding="utf-8")


@router.get("/api/status")
async def get_status() -> dict:
    return {
        "display_duration": app_state.display_duration,
        "is_paused": app_state.is_paused,
        "tiktok_connected": app_state.tiktok_connected,
        "current_pair": app_state.current_pair,
        "vip_queue": list(app_state.vip_queue),
        "normal_queue": list(app_state.normal_queue),
    }


@router.post("/api/config")
async def update_config(cfg: ConfigUpdate) -> dict:
    app_state.display_duration = max(0.5, min(60.0, cfg.display_duration))
    app_state.is_paused = cfg.is_paused
    return {"ok": True, "display_duration": app_state.display_duration}


@router.post("/api/skip")
async def skip_current() -> dict:
    app_state.skip_event.set()
    return {"ok": True}


@router.post("/api/test")
async def add_test_item(item: TestItem) -> dict:
    app_state.enqueue_request(
        user_id=f"test_{int(time.time() * 1000)}",
        nickname="Khách Test",
        name1=item.name1,
        name2=item.name2,
        force_vip=item.is_vip,
    )
    return {"ok": True}