import asyncio
from playwright.async_api import async_playwright

from config import TARGET_URL, UBLOCK_DIR,USER_DATA_DIR
from state import app_state


async def browser_worker() -> None:
    ublock_path = str(UBLOCK_DIR.resolve())
    user_data_path = str(USER_DATA_DIR.resolve())
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_path,
            headless=False,
            viewport={"width": 1000, "height": 800},
            args=[
                f"--disable-extensions-except={ublock_path}",
                f"--load-extension={ublock_path}",
            ],
        )
        try:
            page = context.pages[0] if context.pages else await context.new_page()
            await page.goto(TARGET_URL, wait_until="domcontentloaded")

            while True:
                if app_state.is_paused:
                    await asyncio.sleep(0.3)
                    continue

                item = app_state.pop_next_item()
                if not item:
                    await asyncio.sleep(0.3)
                    continue

                app_state.current_pair = item
                app_state.skip_event.clear()

                try:
                    await page.goto(TARGET_URL, wait_until="domcontentloaded")

                    # Điền tên 2 người
                    text_inputs = page.locator('input[type="text"]')
                    await text_inputs.nth(0).fill(item["name1"])
                    await text_inputs.nth(1).fill(item["name2"])

                    # Bấm nút xem kết quả
                    submit_btn = page.locator(
                        'button[type="submit"], input[type="submit"], form button'
                    ).first
                    await submit_btn.click()

                    # Giữ kết quả hiển thị theo thời gian cấu hình (có thể ngắt ngay nếu bấm Skip)
                    elapsed = 0.0
                    step = 0.2
                    while elapsed < app_state.display_duration:
                        if app_state.skip_event.is_set():
                            break
                        await asyncio.sleep(step)
                        elapsed += step

                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    print(f"❌ Lỗi thao tác trình duyệt: {e}")
                    await asyncio.sleep(1.0)
                finally:
                    app_state.current_pair = None
        except asyncio.CancelledError:
            pass
        finally:
            await context.close()
            print("🛑 Đã đóng trình duyệt Chromium.")