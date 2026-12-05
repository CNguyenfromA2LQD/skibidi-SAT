"""
Vercel Serverless Entrypoint & Local FastAPI Server cho: let's skibidi SAT.
Chạy cục bộ: uvicorn main:app --reload --port 8000
Deploy Vercel: Đẩy lên GitHub -> Import vào Vercel (tự nhận api/index.py & vercel.json).
"""
import json
import os
import re
import sys
import time
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional

# Đảm bảo import được config, database, ai_grader, mailer cả trên Vercel và local
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
API_DIR = os.path.join(ROOT_DIR, "api")
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import admin_content
import ai_grader
import ai_tutor
import claude_client
import config
import database
import mailer
import vocab_bank

app = FastAPI(title="let's skibidi SAT API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo DB ngay khi cold-start trên Vercel
database.init_db()


class RegisterRequest(BaseModel):
    email: str
    full_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class SubmitExamRequest(BaseModel):
    answers: Dict[str, str]
    duration_seconds: int = 0
    send_email: bool = False
    language: str = "vi"


class ExamPayload(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    exam_type: str = Field(pattern="^(SAT|IELTS)$")
    section: str = "General"
    difficulty: str = "Medium"
    duration_minutes: int = Field(ge=5, le=240, default=30)
    description: str = ""
    is_published: bool = True
    mode: str = Field(default="test", pattern="^(test|review)$")
    questions: List[Dict[str, Any]]


class ExplainMistakeRequest(BaseModel):
    exam_id: int
    question_id: str
    user_answer: str = ""
    reasoning: str = Field(default="", max_length=800)
    question: Optional[Dict[str, Any]] = None  # chỉ dùng cho câu do AI sinh ra (không có trong DB)
    language: str = "vi"


class SimilarQuestionRequest(BaseModel):
    exam_id: int
    question_id: str
    language: str = "vi"


class VocabExplainRequest(BaseModel):
    word: str = Field(min_length=1, max_length=60)
    exam: str = "SAT"
    context: str = Field(default="", max_length=400)
    language: str = "vi"


class VocabSentenceRequest(BaseModel):
    word: str = Field(min_length=1, max_length=60)
    sentence: str = Field(min_length=3, max_length=400)
    exam: str = "SAT"
    language: str = "vi"


def _extract_token(authorization: Optional[str]) -> str:
    if not authorization:
        return ""
    if authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return authorization.strip()


def require_user(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    token = _extract_token(authorization)
    user = database.get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập để tiếp tục.")
    return user


def require_admin(user: Dict[str, Any] = Depends(require_user)) -> Dict[str, Any]:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Chỉ tài khoản Admin mới có quyền truy cập.")
    return user


@app.get("/")
def serve_local_frontend():
    index_path = os.path.join(config.ROOT_DIR, "public", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "let's skibidi SAT API is running."}


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app_name": "let's skibidi SAT",
        "claude_api_configured": bool(config.CLAUDE_API_KEY),
        "smtp_configured": bool(config.SMTP_USER and config.SMTP_PASSWORD),
        "claude_models": {"main": config.CLAUDE_MODEL, "fast": config.CLAUDE_FAST_MODEL} if config.CLAUDE_API_KEY else None,
    }


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@app.post("/api/auth/register")
def register(payload: RegisterRequest):
    database.init_db()
    email = payload.email.strip().lower()
    if not EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="Email không hợp lệ.")
    if email == config.ADMIN_DEFAULT_EMAIL:
        raise HTTPException(
            status_code=409,
            detail="Email này là tài khoản Admin. Vui lòng chuyển sang tab Đăng nhập.",
        )

    conn = database.get_conn()
    existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if existing:
        conn.close()
        raise HTTPException(status_code=409, detail="Email này đã được đăng ký. Vui lòng đăng nhập.")

    cur = conn.execute(
        "INSERT INTO users (email, full_name, password_hash, role, created_at) VALUES (?, ?, ?, 'student', ?)",
        (email, payload.full_name.strip(), database.hash_password(payload.password.strip()), database.utc_now_iso()),
    )
    user_id = cur.lastrowid
    conn.commit()
    conn.close()

    user_obj = {"id": user_id, "email": email, "full_name": payload.full_name.strip(), "role": "student"}
    token = database.create_session(user_obj)
    return {"token": token, "user": user_obj}


@app.post("/api/auth/login")
def login(payload: LoginRequest):
    database.init_db()
    email = payload.email.strip().lower()
    password = payload.password.strip()

    # 1. Xác thực trực tiếp tài khoản Admin theo biến môi trường (luôn đồng bộ kể cả sau cold-start)
    if email == config.ADMIN_DEFAULT_EMAIL:
        if password != config.ADMIN_DEFAULT_PASSWORD:
            raise HTTPException(status_code=401, detail="Sai mật khẩu Admin.")
        admin_row = database.ensure_admin_user()
        user_obj = {
            "id": admin_row["id"],
            "email": admin_row["email"],
            "full_name": admin_row["full_name"],
            "role": "admin",
        }
        return {"token": database.create_session(user_obj), "user": user_obj}

    # 2. Xác thực tài khoản học viên trong SQLite
    conn = database.get_conn()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()

    if not row or not database.verify_password(password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Sai email hoặc mật khẩu.")

    user_obj = {
        "id": row["id"],
        "email": row["email"],
        "full_name": row["full_name"],
        "role": row["role"],
    }
    return {"token": database.create_session(user_obj), "user": user_obj}


@app.post("/api/auth/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    token = _extract_token(authorization)
    if token:
        database.delete_session(token)
    return {"status": "logged_out"}


@app.get("/api/auth/me")
def me(user: Dict[str, Any] = Depends(require_user)):
    return {"user": user}


def _row_to_exam(row: Any, include_answers: bool = False) -> Dict[str, Any]:
    questions = json.loads(row["questions_json"])
    mode = row["mode"] if "mode" in row.keys() else "test"
    # Đề ôn tập: học viên cần thấy đáp án + giải thích ngay sau mỗi câu
    if mode == "review":
        include_answers = True
    if not include_answers:
        sanitized = []
        for q in questions:
            q_copy = dict(q)
            q_copy.pop("correct_answer", None)
            q_copy.pop("explanation", None)
            q_copy.pop("option_notes", None)
            sanitized.append(q_copy)
        questions = sanitized
    return {
        "id": row["id"],
        "title": row["title"],
        "exam_type": row["exam_type"],
        "section": row["section"],
        "difficulty": row["difficulty"],
        "duration_minutes": row["duration_minutes"],
        "description": row["description"],
        "is_published": bool(row["is_published"]),
        "mode": mode,
        "questions": questions,
        "question_count": len(questions),
        "updated_at": row["updated_at"],
    }


@app.get("/api/exams")
def list_exams(user: Dict[str, Any] = Depends(require_user)):
    conn = database.get_conn()
    if user["role"] == "admin":
        rows = conn.execute("SELECT * FROM exams ORDER BY id DESC").fetchall()
    else:
        rows = conn.execute("SELECT * FROM exams WHERE is_published = 1 ORDER BY id DESC").fetchall()
    conn.close()
    return {"exams": [_row_to_exam(r, include_answers=(user["role"] == "admin")) for r in rows]}


@app.get("/api/exams/{exam_id}")
def get_exam(exam_id: int, user: Dict[str, Any] = Depends(require_user)):
    conn = database.get_conn()
    row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    conn.close()
    if not row or (not row["is_published"] and user["role"] != "admin"):
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    return {"exam": _row_to_exam(row, include_answers=(user["role"] == "admin"))}


@app.post("/api/exams/{exam_id}/submit")
async def submit_exam(
    exam_id: int,
    payload: SubmitExamRequest,
    background_tasks: BackgroundTasks,
    user: Dict[str, Any] = Depends(require_user),
):
    conn = database.get_conn()
    row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")

    exam = _row_to_exam(row, include_answers=True)
    graded = await ai_grader.grade_submission(exam, payload.answers, language=payload.language)

    email_queued = False
    if payload.send_email and config.SMTP_USER and config.SMTP_PASSWORD:
        background_tasks.add_task(
            mailer.send_result_email,
            user["email"],
            user["full_name"],
            exam["title"],
            exam["exam_type"],
            graded["score_display"],
            graded["correct_count"],
            graded["total_questions"],
            graded["report"],
        )
        email_queued = True

    submitted_at = database.utc_now_iso()
    cur = conn.execute(
        """
        INSERT INTO submissions
        (user_id, exam_id, answers_json, score_display, score_numeric, max_score,
         correct_count, total_questions, duration_seconds, ai_report_json,
         grading_engine, email_sent, submitted_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user["id"],
            exam_id,
            json.dumps(payload.answers, ensure_ascii=False),
            graded["score_display"],
            graded["score_numeric"],
            graded["max_score"],
            graded["correct_count"],
            graded["total_questions"],
            payload.duration_seconds,
            json.dumps(graded["report"], ensure_ascii=False),
            graded["grading_engine"],
            1 if email_queued else 0,
            submitted_at,
        ),
    )
    sub_id = cur.lastrowid
    conn.commit()
    conn.close()

    return {
        "submission_id": sub_id,
        "exam_id": exam_id,
        "exam_title": exam["title"],
        "exam_type": exam["exam_type"],
        "score_display": graded["score_display"],
        "score_numeric": graded["score_numeric"],
        "max_score": graded["max_score"],
        "correct_count": graded["correct_count"],
        "total_questions": graded["total_questions"],
        "duration_seconds": payload.duration_seconds,
        "grading_engine": graded["grading_engine"],
        "email_queued": email_queued,
        "submitted_at": submitted_at,
        "report": graded["report"],
    }


@app.get("/api/submissions/mine")
def my_submissions(user: Dict[str, Any] = Depends(require_user)):
    conn = database.get_conn()
    rows = conn.execute(
        """
        SELECT s.*, e.title AS exam_title, e.exam_type
        FROM submissions s
        JOIN exams e ON e.id = s.exam_id
        WHERE s.user_id = ?
        ORDER BY s.id DESC
        """,
        (user["id"],),
    ).fetchall()
    conn.close()
    return {
        "submissions": [
            {
                "id": r["id"],
                "exam_id": r["exam_id"],
                "exam_title": r["exam_title"],
                "exam_type": r["exam_type"],
                "score_display": r["score_display"],
                "score_numeric": r["score_numeric"],
                "correct_count": r["correct_count"],
                "total_questions": r["total_questions"],
                "duration_seconds": r["duration_seconds"],
                "grading_engine": r["grading_engine"],
                "email_sent": bool(r["email_sent"]),
                "submitted_at": r["submitted_at"],
                "report": json.loads(r["ai_report_json"]),
            }
            for r in rows
        ]
    }


@app.get("/api/admin/overview")
def admin_overview(_admin: Dict[str, Any] = Depends(require_admin)):
    conn = database.get_conn()
    total_users = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    total_students = conn.execute("SELECT COUNT(*) AS c FROM users WHERE role = 'student'").fetchone()["c"]
    total_exams = conn.execute("SELECT COUNT(*) AS c FROM exams").fetchone()["c"]
    total_submissions = conn.execute("SELECT COUNT(*) AS c FROM submissions").fetchone()["c"]
    avg_sat = conn.execute(
        "SELECT AVG(s.score_numeric) AS avg_s FROM submissions s JOIN exams e ON e.id = s.exam_id WHERE e.exam_type = 'SAT'"
    ).fetchone()["avg_s"]
    avg_ielts = conn.execute(
        "SELECT AVG(s.score_numeric) AS avg_i FROM submissions s JOIN exams e ON e.id = s.exam_id WHERE e.exam_type = 'IELTS'"
    ).fetchone()["avg_i"]
    conn.close()
    return {
        "total_users": total_users,
        "total_students": total_students,
        "total_exams": total_exams,
        "total_submissions": total_submissions,
        "avg_sat_score": round(avg_sat, 1) if avg_sat else None,
        "avg_ielts_band": round(avg_ielts, 1) if avg_ielts else None,
        "claude_api_configured": bool(config.CLAUDE_API_KEY),
    }


@app.get("/api/admin/users")
def admin_users(_admin: Dict[str, Any] = Depends(require_admin)):
    conn = database.get_conn()
    rows = conn.execute(
        """
        SELECT u.id, u.email, u.full_name, u.role, u.created_at,
               COUNT(s.id) AS tests_completed
        FROM users u
        LEFT JOIN submissions s ON s.user_id = u.id
        GROUP BY u.id
        ORDER BY u.id DESC
        """
    ).fetchall()
    conn.close()
    return {"users": [dict(r) for r in rows]}


@app.get("/api/admin/submissions")
def admin_submissions(_admin: Dict[str, Any] = Depends(require_admin)):
    conn = database.get_conn()
    rows = conn.execute(
        """
        SELECT s.id, s.score_display, s.score_numeric, s.correct_count, s.total_questions,
               s.duration_seconds, s.grading_engine, s.email_sent, s.submitted_at,
               s.ai_report_json, u.full_name AS student_name, u.email AS student_email,
               e.title AS exam_title, e.exam_type
        FROM submissions s
        JOIN users u ON u.id = s.user_id
        JOIN exams e ON e.id = s.exam_id
        ORDER BY s.id DESC
        """
    ).fetchall()
    conn.close()
    return {
        "submissions": [
            {
                "id": r["id"],
                "student_name": r["student_name"],
                "student_email": r["student_email"],
                "exam_title": r["exam_title"],
                "exam_type": r["exam_type"],
                "score_display": r["score_display"],
                "score_numeric": r["score_numeric"],
                "correct_count": r["correct_count"],
                "total_questions": r["total_questions"],
                "duration_seconds": r["duration_seconds"],
                "grading_engine": r["grading_engine"],
                "email_sent": bool(r["email_sent"]),
                "submitted_at": r["submitted_at"],
                "report": json.loads(r["ai_report_json"]),
            }
            for r in rows
        ]
    }


def _check_exam_payload(payload: "ExamPayload") -> None:
    for i, q in enumerate(payload.questions):
        if not isinstance(q, dict) or not str(q.get("prompt", "")).strip():
            raise HTTPException(status_code=400, detail=f"Câu {i + 1} chưa có nội dung câu hỏi.")
        q.setdefault("id", f"q_{i + 1}")
        if q.get("type", "mcq") == "mcq":
            opts = [o for o in (q.get("options") or []) if str(o).strip()]
            ans = str(q.get("correct_answer", "")).strip().upper()[:1]
            if len(opts) < 2 or ans not in "ABCD"[:len(opts)] or not ans:
                raise HTTPException(status_code=400, detail=f"Câu {i + 1}: cần ít nhất 2 phương án và đáp án A–D hợp lệ.")
            q["correct_answer"] = ans
    titles = [q.get("id") for q in payload.questions]
    if len(set(titles)) != len(titles):
        for i, q in enumerate(payload.questions):
            q["id"] = f"{q.get('id') or 'q'}_{i + 1}"


@app.post("/api/admin/exams")
async def admin_create_exam(payload: ExamPayload, _admin: Dict[str, Any] = Depends(require_admin)):
    _check_exam_payload(payload)
    now = database.utc_now_iso()
    conn = database.get_conn()
    if conn.execute("SELECT 1 FROM exams WHERE title = ?", (payload.title,)).fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Đã có đề trùng tiêu đề. Hãy đặt tên khác.")
    cur = conn.execute(
        """
        INSERT INTO exams
        (title, exam_type, section, difficulty, duration_minutes, description, questions_json, is_published, mode, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.title,
            payload.exam_type,
            payload.section,
            payload.difficulty,
            payload.duration_minutes,
            payload.description,
            json.dumps(payload.questions, ensure_ascii=False),
            1 if payload.is_published else 0,
            payload.mode,
            now,
            now,
        ),
    )
    exam_id = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    conn.close()
    sync = await admin_content.sync_exam(payload.model_dump())
    return {"exam": _row_to_exam(row, include_answers=True), **sync}


@app.put("/api/admin/exams/{exam_id}")
async def admin_update_exam(exam_id: int, payload: ExamPayload, _admin: Dict[str, Any] = Depends(require_admin)):
    _check_exam_payload(payload)
    conn = database.get_conn()
    existing = conn.execute("SELECT id, title FROM exams WHERE id = ?", (exam_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    if conn.execute("SELECT 1 FROM exams WHERE title = ? AND id != ?", (payload.title, exam_id)).fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Đã có đề khác trùng tiêu đề.")
    old_title = existing["title"]
    conn.execute(
        """
        UPDATE exams
        SET title = ?, exam_type = ?, section = ?, difficulty = ?, duration_minutes = ?,
            description = ?, questions_json = ?, is_published = ?, mode = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            payload.title,
            payload.exam_type,
            payload.section,
            payload.difficulty,
            payload.duration_minutes,
            payload.description,
            json.dumps(payload.questions, ensure_ascii=False),
            1 if payload.is_published else 0,
            payload.mode,
            database.utc_now_iso(),
            exam_id,
        ),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    conn.close()
    sync = await admin_content.sync_exam(payload.model_dump(), old_title=old_title)
    return {"exam": _row_to_exam(row, include_answers=True), **sync}


@app.delete("/api/admin/exams/{exam_id}")
async def admin_delete_exam(exam_id: int, _admin: Dict[str, Any] = Depends(require_admin)):
    conn = database.get_conn()
    row = conn.execute("SELECT title FROM exams WHERE id = ?", (exam_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    conn.execute("DELETE FROM exams WHERE id = ?", (exam_id,))
    conn.commit()
    conn.close()
    sync = await admin_content.sync_exam(None, old_title=row["title"])
    return {"status": "deleted", "exam_id": exam_id, **sync}


# ==============================================================================
# KHO TỪ VỰNG & GIA SƯ AI
# ==============================================================================
_AI_CALLS: Dict[int, deque] = defaultdict(deque)


def _check_ai_quota(user: Dict[str, Any]) -> None:
    """Giới hạn số lần gọi AI / người dùng / 10 phút (bộ đếm trong RAM, đủ để chặn spam tốn tiền API)."""
    if user.get("role") == "admin":
        return
    now = time.time()
    calls = _AI_CALLS[user["id"]]
    while calls and now - calls[0] > 600:
        calls.popleft()
    if len(calls) >= config.AI_RATE_LIMIT_PER_10MIN:
        raise HTTPException(status_code=429, detail="Bạn đã dùng AI quá nhiều trong 10 phút. Nghỉ một chút rồi thử lại nhé!")
    calls.append(now)


def _load_question(exam_id: int, question_id: str) -> Dict[str, Any]:
    conn = database.get_conn()
    row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    exam = _row_to_exam(row, include_answers=True)
    for q in exam["questions"]:
        if q.get("id") == question_id:
            q = dict(q)
            q["_exam_section"] = exam["section"]
            q["_exam_mode"] = exam["mode"]
            return q
    raise HTTPException(status_code=404, detail="Không tìm thấy câu hỏi.")


async def _run_ai(coro):
    try:
        return await coro
    except claude_client.ClaudeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@app.get("/api/vocab")
def get_vocab(_user: Dict[str, Any] = Depends(require_user)):
    return {"topics": admin_content.current_vocab_topics()}


@app.post("/api/ai/explain-mistake")
async def ai_explain_mistake(payload: ExplainMistakeRequest, user: Dict[str, Any] = Depends(require_user)):
    _check_ai_quota(user)
    if payload.question_id.startswith("ai_") and payload.question:
        question = payload.question
    else:
        question = _load_question(payload.exam_id, payload.question_id)
        # Ở đề thi thật (test), chỉ cho phân tích sau khi đã nộp bài -> chặn dùng AI để "hỏi đáp án" khi đang thi
        if question.get("_exam_mode") != "review" and user.get("role") != "admin":
            conn = database.get_conn()
            done = conn.execute(
                "SELECT 1 FROM submissions WHERE user_id = ? AND exam_id = ? LIMIT 1", (user["id"], payload.exam_id)
            ).fetchone()
            conn.close()
            if not done:
                raise HTTPException(status_code=403, detail="Hãy nộp bài trước khi nhờ AI phân tích câu này.")
    result = await _run_ai(ai_tutor.explain_mistake(question, payload.user_answer, payload.reasoning, payload.language))
    return {"analysis": result}


@app.post("/api/ai/similar-question")
async def ai_similar_question(payload: SimilarQuestionRequest, user: Dict[str, Any] = Depends(require_user)):
    _check_ai_quota(user)
    question = _load_question(payload.exam_id, payload.question_id)
    topic = question.get("_exam_section", "")
    result = await _run_ai(ai_tutor.similar_question(question, topic, payload.language))
    return {"question": result}


@app.post("/api/ai/vocab/explain")
async def ai_vocab_explain(payload: VocabExplainRequest, user: Dict[str, Any] = Depends(require_user)):
    _check_ai_quota(user)
    result = await _run_ai(ai_tutor.vocab_deep_dive(payload.word, payload.exam, payload.context, payload.language))
    return {"explanation": result}


@app.post("/api/ai/vocab/check-sentence")
async def ai_vocab_check(payload: VocabSentenceRequest, user: Dict[str, Any] = Depends(require_user)):
    _check_ai_quota(user)
    result = await _run_ai(ai_tutor.check_sentence(payload.word, payload.sentence, payload.exam, payload.language))
    return {"feedback": result}

# ---- Luyện tập (Practice) ----
from practice_routes import create_practice_router  # noqa: E402
app.include_router(create_practice_router(require_user, _check_ai_quota))

# ---- Quản trị nội dung (từ vựng qua AI pending, đồng bộ đề) ----
app.include_router(admin_content.create_admin_router(require_admin))
