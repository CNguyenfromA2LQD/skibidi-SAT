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
   - `CLAUDE_API_KEY` **hoặc** `CLAUDE_API_CODE`: dán API key Claude của bạn (`sk-ant-api03-...`) — code nhận cả hai tên
   - *(Tùy chọn)* `CLAUDE_MODEL` (mặc định `claude-sonnet-5-5`, dùng để chấm bài luận & sinh câu hỏi mới) và `CLAUDE_FAST_MODEL` (mặc định `claude-haiku-5-5`, dùng cho giải thích nhanh & từ vựng)
   - *(Tùy chọn)* `AI_RATE_LIMIT_PER_10MIN` (mặc định 40): số lần gọi AI tối đa mỗi học viên trong 10 phút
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

## 3. Tính năng mới (bản cập nhật)

**Đề ôn tập SAT theo chủ đề** (`api/sat_review_bank.py`, `mode = "review"`): 3 bộ Natural Science, Literature, Economics, mỗi bộ 12 câu Reading & Writing phủ đủ 4 domain. Không tính giờ; chọn đáp án xong thấy ngay đúng/sai, giải thích, lý do từng phương án sai, chiến thuật theo dạng câu và từ vựng trong đoạn văn. Kết quả lưu vào Lịch sử dưới dạng "x/12 câu đúng" (không quy đổi thang 1600). Admin có thể chuyển bất kỳ đề nào sang chế độ ôn tập trong trình sửa đề.

**Kho từ vựng** (`api/vocab_bank.py`, tab "Kho từ vựng"): 182 từ/cụm từ, 5 chủ đề SAT + 7 chủ đề IELTS. Có danh sách, flashcard, kiểm tra nhanh (chấm bằng code), phát âm bằng giọng đọc của trình duyệt, đánh dấu "đã thuộc" (lưu trong trình duyệt theo từng tài khoản).

**Gia sư AI** (`api/ai_tutor.py`):
- `POST /api/ai/explain-mistake` — "Vì sao mình sai?": phân tích lối nghĩ của học viên. Với đề thi thử chỉ dùng được sau khi đã nộp bài.
- `POST /api/ai/similar-question` — sinh 1 câu luyện thêm cùng dạng, cùng chủ đề.
- `POST /api/ai/vocab/explain` — giải thích sâu một từ (sắc thái, họ từ, collocation, từ dễ nhầm, mẹo nhớ).
- `POST /api/ai/vocab/check-sentence` — chấm câu học viên tự đặt với từ mới.

Thêm từ vựng: thêm một tuple vào đúng chủ đề trong `api/vocab_bank.py`. Thêm câu ôn tập: thêm một `_q(...)` vào danh sách tương ứng trong `api/sat_review_bank.py` (phương án sẽ được tự xáo trộn để đáp án không dồn vào một chữ cái).
