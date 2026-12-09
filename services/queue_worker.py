import asyncio
from services.love_calculator import calculate_love
from state import app_state


async def queue_worker() -> None:
    while True:
        if app_state.is_paused:
            await asyncio.sleep(0.2)
            continue

        item = app_state.pop_next_item()
        if not item:
            await asyncio.sleep(0.2)
            continue

        # Tính toán kết quả ngay khi đến lượt và gắn vào current_pair
        result = calculate_love(item["name1"], item["name2"])
        item["result"] = result
        app_state.current_pair = item
        app_state.skip_event.clear()

        try:
            elapsed = 0.0
            step = 0.1
            while elapsed < app_state.display_duration:
                if app_state.skip_event.is_set():
                    break
                await asyncio.sleep(step)
                elapsed += step
        except asyncio.CancelledError:
            break
        finally:
            app_state.current_pair = None