"""
Cấu hình cho web luyện thi: let's skibidi SAT (SAT & IELTS AI Prep).
Hỗ trợ chạy cả trên Vercel Serverless và máy cục bộ (localhost).
"""
import os

# ==============================================================================
# 1. BIẾN CLAUDE API KEY (Gắn trực tiếp tại đây hoặc thêm trên Vercel Env Vars)
# ==============================================================================
CLAUDE_API_KEY: str = os.getenv("CLAUDE_API_KEY", "")
CLAUDE_MODEL: str = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
CLAUDE_API_URL: str = "https://api.anthropic.com/v1/messages"
CLAUDE_TIMEOUT_SECONDS: float = 45.0  # Đảm bảo trả kết quả trong vòng 1 phút

# ==============================================================================
# 2. TÀI KHOẢN ADMIN MẶC ĐỊNH
# ==============================================================================
ADMIN_DEFAULT_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@skibidisat.vn")
ADMIN_DEFAULT_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin@123")
ADMIN_DEFAULT_NAME: str = os.getenv("ADMIN_NAME", "Admin Skibidi SAT")

# ==============================================================================
# 3. CẤU HÌNH GỬI EMAIL KẾT QUẢ (OPTIONAL - SMTP)
# ==============================================================================
SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER: str = os.getenv("SMTP_USER", "")
SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM_NAME: str = os.getenv("SMTP_FROM_NAME", "let's skibidi SAT")

# ==============================================================================
# 4. CẤU HÌNH DATABASE (Tự động dùng /tmp trên Vercel vì thư mục gốc read-only)
# ==============================================================================
API_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(API_DIR)
IS_VERCEL = bool(os.getenv("VERCEL"))
DEFAULT_DB = "/tmp/skibidi_sat.db" if IS_VERCEL else os.path.join(ROOT_DIR, "skibidi_sat.db")
DB_PATH: str = os.getenv("DB_PATH", DEFAULT_DB)
SESSION_TTL_HOURS: int = int(os.getenv("SESSION_TTL_HOURS", "168"))  # 7 ngày
