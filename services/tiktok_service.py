from TikTokLive import TikTokLiveClient
from TikTokLive.events import CommentEvent, ConnectEvent, GiftEvent

from config import TIKTOK_USERNAME
from state import app_state

client = TikTokLiveClient(unique_id=TIKTOK_USERNAME)


@client.on(ConnectEvent)
async def on_connect(event: ConnectEvent) -> None:
    app_state.tiktok_connected = True
    print(f"✅ Đã kết nối tới phiên Live của {TIKTOK_USERNAME}")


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


async def run_tiktok_listener() -> None:
    try:
        await client.start()
    except Exception as e:
        app_state.tiktok_connected = False
        print(
            f"⚠️ Chưa kết nối được TikTok Live ({e}). Vẫn có thể dùng chức năng Test trên Web UI."
        )