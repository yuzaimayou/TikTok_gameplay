import os
from pathlib import Path

# Thư mục gốc của dự án
BASE_DIR = Path(__file__).resolve().parent
BROWSERS_DIR = BASE_DIR / "browsers"
TEMPLATE_DIR = BASE_DIR / "web" / "templates"

# Đường dẫn chứa extension uBlock và profile trình duyệt
UBLOCK_DIR = BASE_DIR / "extensions" / "ublock"
USER_DATA_DIR = BASE_DIR / "browser_profile"

# BẮT BUỘC thiết lập trước khi import Playwright ở bất kỳ file nào
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(BROWSERS_DIR)

# Cấu hình TikTok & Web mục tiêu
TIKTOK_USERNAME = "@tiktok.com.gameplay"  # Thay bằng ID kênh của bạn
TARGET_URL = "https://boitinhyeu.vn/"

# Cấu hình hàng đợi & Server
DEFAULT_DISPLAY_DURATION = 5.0  # Giây
VIP_CREDIT_EXPIRE_SECONDS = 300  # 5 phút
MAX_NORMAL_QUEUE_PER_USER = 2
HOST = "127.0.0.1"
PORT = 8000