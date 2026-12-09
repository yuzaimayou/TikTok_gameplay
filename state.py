import asyncio
import re
import time
from collections import deque
from typing import Any, Dict, Optional, Tuple

from config import (
    DEFAULT_DISPLAY_DURATION,
    MAX_NORMAL_QUEUE_PER_USER,
    STATIC_DIR,
    VIP_CREDIT_EXPIRE_SECONDS,
)


class AppState:
    def __init__(self) -> None:
        self.display_duration: float = DEFAULT_DISPLAY_DURATION
        self.is_paused: bool = False
        self.tiktok_connected: bool = False
        self.current_pair: Optional[Dict[str, Any]] = None

        # Cấu hình giao diện & ảnh nền Overlay
        self.bg_image: str = self._detect_existing_bg()
        self.bg_dim: float = 0.45          # Độ tối lớp phủ trên ảnh nền (0.0 -> 0.85)
        self.transparent_mode: bool = False # Bật True nếu muốn nền trong suốt hoàn toàn cho OBS

        self.vip_queue: deque = deque()
        self.normal_queue: deque = deque()
        self.vip_credits: Dict[str, Dict[str, Any]] = {}
        self.skip_event: asyncio.Event = asyncio.Event()

    @staticmethod
    def _detect_existing_bg() -> str:
        """Tự động nhận diện nếu bạn chép sẵn file bg.jpg / bg.png / bg.webp vào web/static/"""
        if STATIC_DIR.exists():
            for ext in ("jpg", "jpeg", "png", "webp"):
                for name in (f"custom_bg.{ext}", f"bg.{ext}"):
                    if (STATIC_DIR / name).exists():
                        return f"/static/{name}?v={int(time.time())}"
        return ""

    @staticmethod
    def parse_names(comment_text: str) -> Optional[Tuple[str, str]]:
        match = re.match(
            r"^\s*([^\+\-\&]{1,25}?)\s*[\+\-\&]\s*([^\+\-\&]{1,25}?)\s*$",
            comment_text,
        )
        if match:
            name1, name2 = match.group(1).strip(), match.group(2).strip()
            if name1 and name2:
                return name1, name2
        return None

    def enqueue_request(
        self,
        user_id: str,
        nickname: str,
        name1: str,
        name2: str,
        force_vip: bool = False,
    ) -> None:
        now = time.time()
        is_vip = force_vip

        if not is_vip and user_id in self.vip_credits:
            credit_info = self.vip_credits[user_id]
            if credit_info["credits"] > 0 and credit_info["expire"] > now:
                credit_info["credits"] -= 1
                is_vip = True
            else:
                del self.vip_credits[user_id]

        item = {
            "user_id": user_id,
            "nickname": nickname,
            "name1": name1,
            "name2": name2,
            "is_vip": is_vip,
            "timestamp": now,
        }

        if is_vip:
            self.vip_queue.append(item)
            print(f"[VIP - HOA HỒNG] {name1} ❤️ {name2} ({nickname})")
        else:
            pending_count = sum(
                1 for x in self.normal_queue if x["user_id"] == user_id
            )
            if pending_count < MAX_NORMAL_QUEUE_PER_USER:
                self.normal_queue.append(item)
                print(f"[THƯỜNG] {name1} ❤️ {name2} ({nickname})")

    def grant_rose_priority(
        self, user_id: str, nickname: str, count: int = 1
    ) -> None:
        upgraded = 0
        remaining_normal = deque()

        while self.normal_queue:
            item = self.normal_queue.popleft()
            if item["user_id"] == user_id and upgraded < count:
                item["is_vip"] = True
                self.vip_queue.append(item)
                upgraded += 1
                print(
                    f"[NÂNG CẤP VIP] Đẩy {item['name1']} ❤️ {item['name2']} ({nickname}) lên đầu!"
                )
            else:
                remaining_normal.append(item)
        self.normal_queue.extend(remaining_normal)

        leftover = count - upgraded
        if leftover > 0:
            current = self.vip_credits.get(user_id, {"credits": 0, "expire": 0})
            self.vip_credits[user_id] = {
                "credits": current["credits"] + leftover,
                "expire": time.time() + VIP_CREDIT_EXPIRE_SECONDS,
            }
            print(
                f"[TÍCH LŨY VIP] {nickname} có {self.vip_credits[user_id]['credits']} lượt chờ."
            )

    def pop_next_item(self) -> Optional[Dict[str, Any]]:
        if self.vip_queue:
            return self.vip_queue.popleft()
        if self.normal_queue:
            return self.normal_queue.popleft()
        return None


app_state = AppState()