# let's skibidi SAT — web tự ôn SAT & IELTS

Giao diện **HTML/CSS/JS** (một trang `public/index.html` + `public/practice.js` + `public/admin.js`) và backend **Python FastAPI** (`main.py` + thư mục `api/`), deploy trên **Vercel**, dùng **Claude API** cho các tác vụ cần ngôn ngữ.

---

## 1. Deploy lên Vercel

1. Đẩy toàn bộ thư mục này lên GitHub (thư mục hiện dùng: `lets-skibidi-sat 5`).
2. Vercel → Project → **Settings → Root Directory** trỏ đúng vào thư mục này.
3. **Settings → Environment Variables**:

| Biến | Bắt buộc | Ý nghĩa |
|---|---|---|
| `CLAUDE_API_KEY` | ✔ | API key Claude (`sk-ant-...`). Code cũng nhận tên `CLAUDE_API_CODE`. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | nên đổi | Tài khoản admin (mặc định `admin@skibidisat.vn` / `Admin@123`). |
| `GITHUB_TOKEN` | nên có | Fine-grained token, chỉ cấp **Contents: Read and write** cho repo này. Dùng để lưu vĩnh viễn bài đọc, từ vựng và đề admin thêm. |
| `GITHUB_REPO` | đi kèm token | `CNguyenfromA2LQD/skibidi-SAT` |
| `GITHUB_APP_DIR` | tuỳ chọn | Thư mục dự án trong repo, mặc định `lets-skibidi-sat 5`. **Đổi biến này nếu đổi tên thư mục.** |
| `CLAUDE_MODEL` / `CLAUDE_FAST_MODEL` | tuỳ chọn | Mặc định `claude-sonnet-5-5` (việc nặng) / `claude-haiku-5-5` (việc nhẹ). |
| `AI_RATE_LIMIT_PER_10MIN` | tuỳ chọn | Số lượt gọi AI mỗi học viên / 10 phút (mặc định 40, admin không giới hạn). |
| `ARTICLE_MAX_SEARCHES`, `ARTICLES_PER_USER_PER_DAY` | tuỳ chọn | Lượt web search mỗi bài đọc AI (4) và số bài đọc AI mỗi ngày (5). |
| `ADMIN_VOCAB_MAX_WORDS` | tuỳ chọn | Số từ tối đa mỗi lần nhờ AI soạn (30). |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` | tuỳ chọn | Gửi kết quả qua email. |

`vercel.json` đặt `maxDuration: 120` vì tạo bài đọc có tìm nguồn web mất 30–90 giây.

> **Về lưu trữ:** database SQLite nằm ở `/tmp` trên Vercel và bị xoá mỗi lần server khởi động lại (tài khoản, lịch sử làm bài sẽ mất). Nội dung quan trọng — bài đọc đã lưu, từ vựng và đề admin thêm — được **commit vào repo** qua `GITHUB_TOKEN` nên không mất. Mỗi lần commit, Vercel tự deploy lại khoảng 1 phút.

## 2. Chạy trên máy

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
Mở `http://127.0.0.1:8000`.

---

## 3. Tính năng

### Kho đề (`api/sat_bank.py`, `api/sat_review_bank.py`)
- **Đề ôn tập SAT** (chế độ `review`, không tính giờ, hiện đáp án và giải thích từng phương án ngay sau mỗi câu): 6 bộ × 12 câu — Natural Science, Literature, Economics, History & Civics, Humanities & Arts, Psychology & Social Science.
- **Đề thi thử** có tính giờ (SAT, IELTS), chấm bằng code; AI phân tích lỗi sai và chấm bài luận IELTS.

### Luyện tập (`public/practice.js`, `api/practice_*.py`)
- **SAT** → 6 chủ đề; mỗi chủ đề có đề ôn tập, 2 bài tập kỹ năng và bài đọc nâng cao.
- **IELTS** → Reading (T/F/NG, Matching Headings, Sentence & Summary Completion), Writing (Task 1 bảng/quy trình, Task 2, paraphrase), Từ vựng & Ngữ pháp (word form, collocation, linking words).
- **Bài đọc AI:** Claude tìm 2–4 nguồn uy tín trên web, viết lại thành bài mới kèm câu hỏi trắc nghiệm, điền từ và câu viết mở (AI nhận xét / ước lượng band). Bài **không tự lưu**; bấm **☆ Lưu bài này** để giữ trong mục **📌 Bài đã lưu**. Điểm mỗi lần kiểm tra được ghi lại trong trình duyệt.

### Kho từ vựng (`api/vocab_bank.py`)
182 từ có sẵn trong 12 chủ đề SAT/IELTS + từ admin thêm. Danh sách, flashcard, kiểm tra nhanh, phát âm, đánh dấu đã thuộc; AI giải thích sâu và chấm câu tự đặt.

### Admin (`api/admin_content.py`, `public/admin.js`)
- **📚 Từ vựng qua AI pending:** dán danh sách từ (mỗi dòng một từ) → Claude phân loại SAT/IELTS, chọn chủ đề (hoặc đề xuất chủ đề mới) và soạn nghĩa tiếng Việt, định nghĩa, ví dụ, đồng nghĩa, trái nghĩa, collocation, họ từ, mức CEFR → hàng **Chờ duyệt**, cảnh báo từ trùng hoặc sai chính tả → sửa trực tiếp → **Duyệt**. Từ đã duyệt hiện ngay trong Kho từ vựng (nhãn "MỚI") và được commit vào `api/custom_vocab.json`.
- **📝 Đề thi:** tạo / sửa / xoá đề, có ô đoạn văn, skill, giải thích; nhập nhanh bằng JSON; chọn chế độ thi thử hoặc ôn tập. Mọi thay đổi được commit vào `api/custom_exams.json` (xoá một đề có sẵn cũng được ghi lại để không tự hiện lại).
- Thống kê người dùng và kết quả thi.

### File dữ liệu do web tự ghi (commit qua GitHub)
| File | Nội dung |
|---|---|
| `api/practice_articles.json` | Bài đọc AI đã lưu |
| `api/custom_vocab.json` | `{"topics": [...], "words": [...]}` — chủ đề & từ admin đã duyệt |
| `api/custom_exams.json` | Đề admin tạo/sửa; mục `{"title": "...", "deleted": true}` ẩn một đề có sẵn |

Có thể sửa tay các file này trên GitHub; định dạng giống hệt dữ liệu web ghi ra.

---

## 4. Cấu trúc

```
main.py                 FastAPI app: xác thực, đề thi, chấm điểm, AI tutor, admin
api/
  config.py             biến môi trường
  database.py           SQLite + seed đề (có sẵn + custom_exams.json)
  claude_client.py      gọi Claude Messages API
  ai_grader.py          nhận xét sau khi nộp đề
  ai_tutor.py           "vì sao sai", câu tương tự, giải thích từ, chấm câu
  sat_bank.py           đề thi thử SAT
  sat_review_bank.py    6 bộ đề ôn tập SAT
  vocab_bank.py         kho từ vựng (có sẵn + custom)
  practice_bank.py      bài tập kỹ năng SAT/IELTS + bài đọc mẫu
  practice_ai.py        sinh bài đọc (web search), nhận xét câu tự luận
  practice_routes.py    API phần Luyện tập, lưu bài đọc
  admin_content.py      admin: từ vựng AI pending, đồng bộ đề
  github_store.py       commit file JSON lên GitHub
  mailer.py             gửi email kết quả
public/
  index.html            giao diện chính
  practice.js           giao diện Luyện tập
  admin.js              giao diện admin Từ vựng
```
