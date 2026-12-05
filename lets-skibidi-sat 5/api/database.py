"""
Cơ sở dữ liệu SQLite, băm mật khẩu PBKDF2-HMAC-SHA256, token HMAC-SHA256 stateless
(chống mất phiên khi Vercel cold-start) và đồng bộ tài khoản Admin cho let's skibidi SAT.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import config
import sat_bank
import sat_review_bank


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        120_000,
    )
    return f"{salt_hex}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    actual = hash_password(password, salt_hex).split("$", 1)[1]
    return secrets.compare_digest(actual, expected_hex)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_admin_user(conn: Optional[sqlite3.Connection] = None) -> Dict[str, Any]:
    """Luôn đảm bảo tài khoản Admin tồn tại và đồng bộ đúng với ADMIN_EMAIL / ADMIN_PASSWORD."""
    own_conn = conn is None
    if own_conn:
        conn = get_conn()
    cur = conn.cursor()
    admin_email = config.ADMIN_DEFAULT_EMAIL.strip().lower()
    admin_hash = hash_password(config.ADMIN_DEFAULT_PASSWORD)
    row = cur.execute("SELECT * FROM users WHERE email = ?", (admin_email,)).fetchone()
    if not row:
        cur.execute(
            "INSERT INTO users (email, full_name, password_hash, role, created_at) VALUES (?, ?, ?, 'admin', ?)",
            (admin_email, config.ADMIN_DEFAULT_NAME, admin_hash, utc_now_iso()),
        )
        conn.commit()
        row = cur.execute("SELECT * FROM users WHERE email = ?", (admin_email,)).fetchone()
    else:
        # Đồng bộ lại role='admin' và password_hash nếu biến môi trường thay đổi
        if row["role"] != "admin" or not verify_password(config.ADMIN_DEFAULT_PASSWORD, row["password_hash"]):
            cur.execute(
                "UPDATE users SET role = 'admin', full_name = ?, password_hash = ? WHERE id = ?",
                (config.ADMIN_DEFAULT_NAME, admin_hash, row["id"]),
            )
            conn.commit()
            row = cur.execute("SELECT * FROM users WHERE id = ?", (row["id"],)).fetchone()
    result = dict(row)
    if own_conn:
        conn.close()
    return result


def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            exam_type TEXT NOT NULL,
            section TEXT NOT NULL,
            difficulty TEXT NOT NULL DEFAULT 'Medium',
            duration_minutes INTEGER NOT NULL DEFAULT 30,
            description TEXT NOT NULL DEFAULT '',
            questions_json TEXT NOT NULL,
            is_published INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            answers_json TEXT NOT NULL,
            score_display TEXT NOT NULL,
            score_numeric REAL NOT NULL,
            max_score REAL NOT NULL,
            correct_count INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            duration_seconds INTEGER NOT NULL DEFAULT 0,
            ai_report_json TEXT NOT NULL,
            grading_engine TEXT NOT NULL DEFAULT 'local-fast-engine',
            email_sent INTEGER NOT NULL DEFAULT 0,
            submitted_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
        );
        """
    )

    # Migration: cột "mode" ("test" = thi thử có giờ, "review" = ôn tập xem đáp án ngay)
    exam_cols = {r["name"] for r in cur.execute("PRAGMA table_info(exams)").fetchall()}
    if "mode" not in exam_cols:
        cur.execute("ALTER TABLE exams ADD COLUMN mode TEXT NOT NULL DEFAULT 'test'")

    ensure_admin_user(conn)

    # Thêm các đề mẫu còn thiếu (so theo tiêu đề) -> DB cũ cũng tự nhận đề ôn tập mới
    existing_titles = {r["title"] for r in cur.execute("SELECT title FROM exams").fetchall()}
    now = utc_now_iso()
    for ex in get_seed_exams():
        if ex["title"] in existing_titles:
            continue
        cur.execute(
            """
            INSERT INTO exams
            (title, exam_type, section, difficulty, duration_minutes, description, questions_json, is_published, mode, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ex["title"],
                ex["exam_type"],
                ex["section"],
                ex["difficulty"],
                ex["duration_minutes"],
                ex["description"],
                json.dumps(ex["questions"], ensure_ascii=False),
                0 if ex.get("is_published") is False else 1,
                ex.get("mode", "test"),
                now,
                now,
            ),
        )

    conn.commit()
    conn.close()


# ==============================================================================
# STATELESS SIGNED TOKENS (HMAC-SHA256) — KHÔNG BỊ MẤT SESSION KHI COLD-START
# ==============================================================================
def _b64u_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64u_decode(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


def create_session(user: Dict[str, Any]) -> str:
    exp = int((datetime.now(timezone.utc) + timedelta(hours=config.SESSION_TTL_HOURS)).timestamp())
    payload = {
        "uid": user["id"],
        "email": user["email"],
        "name": user["full_name"],
        "role": user["role"],
        "exp": exp,
    }
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    p_b64 = _b64u_encode(raw)
    sig = hmac.new(config.AUTH_SECRET.encode("utf-8"), p_b64.encode("ascii"), hashlib.sha256).digest()
    return f"{p_b64}.{_b64u_encode(sig)}"


def get_user_by_token(token: str) -> Optional[Dict[str, Any]]:
    if not token or "." not in token:
        return None
    try:
        p_b64, sig_b64 = token.split(".", 1)
        expected_sig = hmac.new(config.AUTH_SECRET.encode("utf-8"), p_b64.encode("ascii"), hashlib.sha256).digest()
        if not hmac.compare_digest(_b64u_encode(expected_sig), sig_b64):
            return None
        payload = json.loads(_b64u_decode(p_b64).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(datetime.now(timezone.utc).timestamp()):
            return None
    except Exception:
        return None

    email = str(payload.get("email", "")).strip().lower()
    if not email:
        return None

    # Đảm bảo bảng và user tồn tại trong SQLite (tự phục hồi nếu Vercel vừa cold-start /tmp)
    init_db()
    conn = get_conn()
    row = conn.execute("SELECT id, email, full_name, role, created_at FROM users WHERE email = ?", (email,)).fetchone()
    if not row:
        role = "admin" if email == config.ADMIN_DEFAULT_EMAIL else "student"
        cur = conn.execute(
            "INSERT INTO users (email, full_name, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (email, payload.get("name", email.split("@")[0]), hash_password(secrets.token_hex(16)), role, utc_now_iso()),
        )
        conn.commit()
        row = conn.execute("SELECT id, email, full_name, role, created_at FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


def delete_session(_token: str) -> None:
    # Stateless token: client xóa khỏi localStorage khi đăng xuất
    return None


def _builtin_seed_exams() -> List[Dict[str, Any]]:
    ielts_exam = {
        "title": "IELTS Academic Practice Test #1 (Reading & Writing Task 2)",
        "exam_type": "IELTS",
        "section": "Reading + Writing Task 2",
        "difficulty": "Hard",
        "duration_minutes": 35,
        "description": "Đề IELTS Academic kết hợp Reading và Writing Task 2 chấm theo 4 tiêu chí chuẩn Band 0.0–9.0.",
        "questions": [
            {
                "id": "ielts_q1",
                "type": "mcq",
                "skill": "IELTS Reading — True / False / Not Given",
                "passage": "Urban vertical farming uses controlled-environment agriculture to grow leafy greens inside stacked indoor layers. While it cuts water consumption by up to 95% compared to open-field farming, high electricity demand for LED lighting currently limits its profitability for staple grain crops such as wheat and rice.",
                "prompt": "Statement: Vertical farming is currently more profitable than open-field farming for growing wheat.",
                "options": ["A. TRUE", "B. FALSE", "C. NOT GIVEN"],
                "correct_answer": "B",
                "explanation": "The passage states high electricity demand limits profitability for staple grain crops such as wheat."
            },
            {
                "id": "ielts_q2",
                "type": "mcq",
                "skill": "IELTS Reading — Detail Comprehension",
                "passage": "Urban vertical farming uses controlled-environment agriculture to grow leafy greens inside stacked indoor layers. While it cuts water consumption by up to 95% compared to open-field farming, high electricity demand for LED lighting currently limits its profitability for staple grain crops such as wheat and rice.",
                "prompt": "What is identified as the primary environmental advantage of vertical farming in the passage?",
                "options": [
                    "A. Zero electricity usage",
                    "B. Up to 95% reduction in water consumption",
                    "C. Higher wheat yields per hectare",
                    "D. Elimination of LED lighting"
                ],
                "correct_answer": "B",
                "explanation": "The text directly highlights cutting water consumption by up to 95% compared to open-field farming."
            },
            {
                "id": "ielts_q3",
                "type": "mcq",
                "skill": "IELTS Reading — Inference",
                "passage": "Recent longitudinal studies suggest that bilingual children often develop stronger executive control—the ability to switch tasks and filter distractions—earlier than monolingual peers, though vocabulary size in each individual language may initially appear slightly smaller.",
                "prompt": "Which conclusion is best supported by the passage?",
                "options": [
                    "A. Bilingualism permanently reduces total vocabulary.",
                    "B. Managing two languages may accelerate task-switching skills.",
                    "C. Monolingual children cannot develop executive control.",
                    "D. Bilingual children perform worse in reading comprehension."
                ],
                "correct_answer": "B",
                "explanation": "The passage links bilingualism with earlier development of executive control (task switching)."
            },
            {
                "id": "ielts_q4",
                "type": "essay",
                "skill": "IELTS Writing Task 2 — Opinion Essay",
                "passage": "Write at least 150–250 words. Claude AI evaluates Task Response, Coherence & Cohesion, Lexical Resource, and Grammatical Range & Accuracy.",
                "prompt": "Some people believe that artificial intelligence tools should be freely allowed in university assignments, while others argue they hinder critical thinking. Discuss both views and give your own opinion.",
                "options": [],
                "correct_answer": "",
                "explanation": "Address both views clearly, state your position, organize into 4 cohesive paragraphs, and use varied academic vocabulary."
            }
        ],
    }
    return sat_review_bank.get_sat_review_sets() + sat_bank.get_sat_exams() + [ielts_exam]


def builtin_seed_titles() -> List[str]:
    return [e["title"] for e in _builtin_seed_exams()]


def _load_custom_exams() -> List[Dict[str, Any]]:
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_exams.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def get_seed_exams() -> List[Dict[str, Any]]:
    """Đề có sẵn + đề admin đã lưu trong custom_exams.json.
    Mục custom trùng tiêu đề sẽ thay thế đề có sẵn; mục {"title": ..., "deleted": true} sẽ ẩn đề có sẵn đó."""
    exams = {e["title"]: e for e in _builtin_seed_exams()}
    for c in _load_custom_exams():
        title = c.get("title") if isinstance(c, dict) else None
        if not title:
            continue
        if c.get("deleted"):
            exams.pop(title, None)
            continue
        if c.get("exam_type") in ("SAT", "IELTS") and isinstance(c.get("questions"), list) and c["questions"]:
            exams[title] = {
                "title": title, "exam_type": c["exam_type"], "section": c.get("section") or "General",
                "difficulty": c.get("difficulty") or "Medium", "duration_minutes": int(c.get("duration_minutes") or 30),
                "description": c.get("description") or "", "mode": c.get("mode") if c.get("mode") in ("test", "review") else "test",
                "is_published": c.get("is_published", True) is not False, "questions": c["questions"],
            }
    return list(exams.values())
