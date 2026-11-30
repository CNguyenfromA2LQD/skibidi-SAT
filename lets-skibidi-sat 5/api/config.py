"""
Cấu hình cho web luyện thi: let's skibidi SAT (SAT & IELTS AI Prep).
Hỗ trợ chạy cả trên Vercel Serverless và máy cục bộ (localhost).
"""
import os


def _clean_env(key: str, default: str = "") -> str:
    val = os.getenv(key)
    if val is None:
        return default
    val = val.strip()
    # Tự động bỏ dấu ngoặc kép/đơn nếu người dùng lỡ dán kèm khi nhập trên Vercel
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        val = val[1:-1].strip()
    return val or default


# ==============================================================================
# 1. BIẾN CLAUDE API KEY (Gắn trực tiếp tại đây hoặc thêm trên Vercel Env Vars)
# ==============================================================================
# Chấp nhận cả 2 tên biến: CLAUDE_API_KEY (tên cũ trong README) và CLAUDE_API_CODE (tên đang đặt trên Vercel)
CLAUDE_API_KEY: str = _clean_env("CLAUDE_API_KEY", "") or _clean_env("CLAUDE_API_CODE", "")
# Model "claude-3-5-sonnet-20241022" cũ đã bị Anthropic ngừng phục vụ -> mọi lệnh gọi đều lỗi và
# web lặng lẽ rơi về "local-fast-engine". Dùng model hiện hành; có thể đổi qua biến môi trường.
CLAUDE_MODEL: str = _clean_env("CLAUDE_MODEL", "claude-sonnet-5-5")          # chấm bài, tạo câu hỏi
CLAUDE_FAST_MODEL: str = _clean_env("CLAUDE_FAST_MODEL", "claude-haiku-5-5")  # giải thích nhanh, từ vựng
# Giới hạn số lần gọi AI mỗi người dùng để tránh tốn tiền API (mỗi cửa sổ 10 phút)
AI_RATE_LIMIT_PER_10MIN: int = int(_clean_env("AI_RATE_LIMIT_PER_10MIN", "40"))
CLAUDE_API_URL: str = "https://api.anthropic.com/v1/messages"
CLAUDE_TIMEOUT_SECONDS: float = 45.0  # Đảm bảo trả kết quả trong vòng 1 phút

# ==============================================================================
# 2. TÀI KHOẢN ADMIN MẶC ĐỊNH
# ==============================================================================
ADMIN_DEFAULT_EMAIL: str = _clean_env("ADMIN_EMAIL", "admin@skibidisat.vn").lower()
ADMIN_DEFAULT_PASSWORD: str = _clean_env("ADMIN_PASSWORD", "Admin@123")
ADMIN_DEFAULT_NAME: str = _clean_env("ADMIN_NAME", "Admin Skibidi SAT")

# Khóa ký phiên đăng nhập stateless (HMAC-SHA256) giúp không bị văng đăng nhập khi Vercel cold-start
AUTH_SECRET: str = _clean_env(
    "AUTH_SECRET",
    f"skibidi-sat::{ADMIN_DEFAULT_EMAIL}::{ADMIN_DEFAULT_PASSWORD}::{CLAUDE_API_KEY[:12]}",
)

# ==============================================================================
# 3. CẤU HÌNH GỬI EMAIL KẾT QUẢ (OPTIONAL - SMTP)
# ==============================================================================
SMTP_HOST: str = _clean_env("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT: int = int(_clean_env("SMTP_PORT", "587"))
SMTP_USER: str = _clean_env("SMTP_USER", "")
SMTP_PASSWORD: str = _clean_env("SMTP_PASSWORD", "").replace(" ", "")
SMTP_FROM_NAME: str = _clean_env("SMTP_FROM_NAME", "let's skibidi SAT")

# ==============================================================================
# 4. CẤU HÌNH DATABASE (Tự động dùng /tmp trên Vercel vì thư mục gốc read-only)
# ==============================================================================
API_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(API_DIR)
IS_VERCEL = bool(os.getenv("VERCEL"))
DEFAULT_DB = "/tmp/skibidi_sat.db" if IS_VERCEL else os.path.join(ROOT_DIR, "skibidi_sat.db")
DB_PATH: str = _clean_env("DB_PATH", DEFAULT_DB)
SESSION_TTL_HOURS: int = int(_clean_env("SESSION_TTL_HOURS", "168"))  # 7 ngày
