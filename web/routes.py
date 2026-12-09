import base64
import time
from typing import Optional
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from config import STATIC_DIR, TEMPLATE_DIR
from services.tiktok_service import tiktok_manager
from state import app_state

router = APIRouter()


class TikTokConnectRequest(BaseModel):
    username: str


class ConfigUpdate(BaseModel):
    display_duration: float
    is_paused: bool


class BackgroundUpdate(BaseModel):
    image_data: Optional[str] = None
    clear_image: bool = False
    bg_dim: float = 0.45
    transparent_mode: bool = False


class TestItem(BaseModel):
    name1: str
    name2: str
    is_vip: bool = False


@router.get("/", response_class=HTMLResponse)
async def get_control_panel() -> str:
    return (TEMPLATE_DIR / "index.html").read_text(encoding="utf-8")


@router.get("/overlay", response_class=HTMLResponse)
async def get_overlay_page() -> str:
    return (TEMPLATE_DIR / "overlay.html").read_text(encoding="utf-8")


@router.get("/api/status")
async def get_status() -> dict:
    return {
        "display_duration": app_state.display_duration,
        "is_paused": app_state.is_paused,
        "tiktok_username": app_state.tiktok_username,
        "tiktok_connected": app_state.tiktok_connected,
        "tiktok_connecting": app_state.tiktok_connecting,
        "tiktok_error": app_state.tiktok_error,
        "current_pair": app_state.current_pair,
        "vip_queue": list(app_state.vip_queue),
        "normal_queue": list(app_state.normal_queue),
        "bg_image": app_state.bg_image,
        "bg_dim": app_state.bg_dim,
        "transparent_mode": app_state.transparent_mode,
    }


@router.post("/api/tiktok/connect")
async def reconnect_tiktok(req: TikTokConnectRequest) -> dict:
    cleaned = app_state.normalize_username(req.username)
    if not cleaned:
        raise HTTPException(status_code=400, detail="Vui lòng nhập ID TikTok hợp lệ.")
    await tiktok_manager.connect(cleaned)
    return {"ok": True, "username": app_state.tiktok_username}


@router.post("/api/config")
async def update_config(cfg: ConfigUpdate) -> dict:
    app_state.display_duration = max(0.5, min(60.0, cfg.display_duration))
    app_state.is_paused = cfg.is_paused
    return {"ok": True, "display_duration": app_state.display_duration}


@router.post("/api/background")
async def update_background(bg: BackgroundUpdate) -> dict:
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    app_state.bg_dim = max(0.0, min(0.85, bg.bg_dim))
    app_state.transparent_mode = bg.transparent_mode

    if bg.clear_image:
        for f in STATIC_DIR.glob("custom_bg.*"):
            f.unlink(missing_ok=True)
        app_state.bg_image = ""
    elif bg.image_data:
        if bg.image_data.startswith("data:image/"):
            try:
                header, encoded = bg.image_data.split(",", 1)
                ext = header.split(";")[0].split("/")[1].lower()
                if ext not in ("jpeg", "jpg", "png", "webp", "gif"):
                    ext = "png"
                for f in STATIC_DIR.glob("custom_bg.*"):
                    f.unlink(missing_ok=True)
                target_file = STATIC_DIR / f"custom_bg.{ext}"
                target_file.write_bytes(base64.b64decode(encoded))
                app_state.bg_image = f"/static/custom_bg.{ext}?v={int(time.time())}"
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Lỗi đọc ảnh: {e}")
        elif bg.image_data.startswith(("http://", "https://", "/static/")):
            app_state.bg_image = bg.image_data

    return {
        "ok": True,
        "bg_image": app_state.bg_image,
        "bg_dim": app_state.bg_dim,
        "transparent_mode": app_state.transparent_mode,
    }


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