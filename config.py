
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "web" / "templates"
STATIC_DIR = BASE_DIR / "web" / "static"

TIKTOK_USERNAME = "@tiktok.com.gameplay"  # Thay bằng ID kênh của bạn

DEFAULT_DISPLAY_DURATION = 5.0
VIP_CREDIT_EXPIRE_SECONDS = 300
MAX_NORMAL_QUEUE_PER_USER = 2
HOST = "127.0.0.1"
PORT = 8000