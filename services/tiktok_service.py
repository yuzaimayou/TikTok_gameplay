import asyncio
from typing import Optional

from TikTokLive import TikTokLiveClient
from TikTokLive.events import CommentEvent, ConnectEvent, DisconnectEvent, GiftEvent

from state import app_state


class TikTokManager:
    def __init__(self) -> None:
        self.client: Optional[TikTokLiveClient] = None
        self.task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()

    def _create_client(self, username: str) -> TikTokLiveClient:
        client = TikTokLiveClient(unique_id=username)

        @client.on(ConnectEvent)
        async def on_connect(event: ConnectEvent) -> None:
            app_state.tiktok_connected = True
            app_state.tiktok_connecting = False
            app_state.tiktok_error = ""
            print(f"✅ Đã kết nối thành công tới phiên Live của @{username}")

        @client.on(DisconnectEvent)
        async def on_disconnect(event: DisconnectEvent) -> None:
            app_state.tiktok_connected = False
            app_state.tiktok_connecting = False
            print(f"🔌 Đã ngắt kết nối khỏi phiên Live của @{username}")

        @client.on(CommentEvent)
        async def on_comment(event: CommentEvent) -> None:
            parsed = app_state.parse_names(event.comment)
            if parsed:
                name1, name2 = parsed
                app_state.enqueue_request(
                    user_id=str(event.user.unique_id),
                    nickname=event.user.nickname,
                    name1=name1,
                    name2=name2,
                )

        @client.on(GiftEvent)
        async def on_gift(event: GiftEvent) -> None:
            gift_name = (event.gift.name or "").lower()
            if "rose" in gift_name or "hoa hồng" in gift_name:
                if getattr(event, "repeat_end", True):
                    count = getattr(event, "repeat_count", 1) or 1
                    app_state.grant_rose_priority(
                        user_id=str(event.user.unique_id),
                        nickname=event.user.nickname,
                        count=count,
                    )

        return client

    async def stop(self) -> None:
        """Dừng kết nối hiện tại một cách an toàn"""
        if self.client is not None:
            try:
                await self.client.disconnect()
            except Exception:
                pass
            self.client = None

        if self.task is not None and not self.task.done():
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None

        app_state.tiktok_connected = False
        app_state.tiktok_connecting = False

    async def connect(self, username: Optional[str] = None) -> None:
        """Ngắt kết nối cũ (nếu có) và tạo kết nối mới tới TikTok Live"""
        async with self._lock:
            await self.stop()

            target = (
                app_state.save_username(username)
                if username
                else app_state.tiktok_username
            )

            if not target or target == "nhap_id_tiktok_cua_ban":
                app_state.tiktok_error = "Chưa nhập ID kênh TikTok hợp lệ."
                return

            app_state.tiktok_connecting = True
            app_state.tiktok_error = ""
            self.client = self._create_client(target)
            self.task = asyncio.create_task(self._run_listener(self.client, target))

    async def _run_listener(self, client: TikTokLiveClient, username: str) -> None:
        try:
            print(f"🔄 Đang kết nối tới phiên Live của @{username}...")
            await client.start()
        except asyncio.CancelledError:
            pass
        except Exception as e:
            app_state.tiktok_connected = False
            app_state.tiktok_error = f"Không thể kết nối @{username} (Kênh chưa bật Live hoặc sai ID)"
            print(f"⚠️ Lỗi kết nối TikTok (@{username}): {e}")
        finally:
            app_state.tiktok_connecting = False


tiktok_manager = TikTokManager()