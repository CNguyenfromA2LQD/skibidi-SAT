# let's skibidi SAT (SAT & IELTS AI Practice — GitHub + Vercel Ready)

Web luyện đề **SAT & IELTS** dùng **HTML/CSS/JS** cho giao diện và **Python FastAPI** cho các tác vụ nhanh (xác thực email, chấm trắc nghiệm, gọi Claude AI, gửi mail SMTP, quản trị Admin).

## 1. Đẩy code lên GitHub & Deploy lên Vercel (3 bước)

1. Giải nén thư mục `lets-skibidi-sat/` và đẩy lên GitHub:
   ```bash
   cd lets-skibidi-sat
   git init
   git add .
   git commit -m "Initial commit: let's skibidi SAT"
   git branch -M main
   git remote add origin https://github.com/<username>/lets-skibidi-sat.git
   git push -u origin main
   ```
2. Vào [Vercel](https://vercel.com) → **Add New Project** → chọn repo `lets-skibidi-sat`.
3. Trong mục **Environment Variables** trên Vercel, thêm:
   - `CLAUDE_API_KEY`: dán API key Claude của bạn (`sk-ant-api03-...`)
   - *(Tùy chọn)* `ADMIN_EMAIL` & `ADMIN_PASSWORD` (mặc định: `admin@skibidisat.vn` / `Admin@123`)
   - *(Tùy chọn gửi mail)* `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`
4. Bấm **Deploy** — Vercel sẽ tự nhận `vercel.json`, `requirements.txt`, `api/index.py` và `public/index.html`.

> **Lưu ý về cơ sở dữ liệu trên Vercel:** Hệ thống tự động dùng `/tmp/skibidi_sat.db` khi chạy trên Vercel Serverless nên hoạt động ngay lập tức không bị lỗi chỉ đọc. Vì `/tmp` của Serverless sẽ làm mới sau mỗi lần cold-start, nếu bạn cần lưu dữ liệu vĩnh viễn cho nhiều người dùng thực tế, bạn có thể đổi kết nối sang Turso/Postgres hoặc chạy trên VPS/Render.

## 2. Chạy thử trên máy tính (Local)

```bash
pip install -r requirements.txt
uvicorn api.index:app --reload --port 8000
```
Mở `http://127.0.0.1:8000`.
