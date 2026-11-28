"""
Cơ sở dữ liệu SQLite, băm mật khẩu an toàn PBKDF2-HMAC-SHA256 và dữ liệu đề thi SAT/IELTS
cho ứng dụng let's skibidi SAT.
"""
import hashlib
import json
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import config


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

        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            expires_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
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

    cur.execute("SELECT id FROM users WHERE email = ?", (config.ADMIN_DEFAULT_EMAIL.lower(),))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (email, full_name, password_hash, role, created_at) VALUES (?, ?, ?, 'admin', ?)",
            (
                config.ADMIN_DEFAULT_EMAIL.lower(),
                config.ADMIN_DEFAULT_NAME,
                hash_password(config.ADMIN_DEFAULT_PASSWORD),
                utc_now_iso(),
            ),
        )

    cur.execute("SELECT COUNT(*) AS cnt FROM exams")
    if cur.fetchone()["cnt"] == 0:
        now = utc_now_iso()
        for ex in get_seed_exams():
            cur.execute(
                """
                INSERT INTO exams
                (title, exam_type, section, difficulty, duration_minutes, description, questions_json, is_published, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (
                    ex["title"],
                    ex["exam_type"],
                    ex["section"],
                    ex["difficulty"],
                    ex["duration_minutes"],
                    ex["description"],
                    json.dumps(ex["questions"], ensure_ascii=False),
                    now,
                    now,
                ),
            )

    conn.commit()
    conn.close()


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=config.SESSION_TTL_HOURS)
    conn = get_conn()
    conn.execute(
        "INSERT INTO sessions (token, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
        (token, user_id, expires.isoformat(), now.isoformat()),
    )
    conn.commit()
    conn.close()
    return token


def get_user_by_token(token: str) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    conn = get_conn()
    row = conn.execute(
        """
        SELECT u.id, u.email, u.full_name, u.role, u.created_at, s.expires_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.token = ?
        """,
        (token,),
    ).fetchone()
    conn.close()
    if not row:
        return None
    if datetime.fromisoformat(row["expires_at"]) < datetime.now(timezone.utc):
        return None
    return {
        "id": row["id"],
        "email": row["email"],
        "full_name": row["full_name"],
        "role": row["role"],
        "created_at": row["created_at"],
    }


def delete_session(token: str) -> None:
    conn = get_conn()
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


def get_seed_exams() -> List[Dict[str, Any]]:
    return [
        {
            "title": "Digital SAT Practice Test #1 (Reading, Writing & Math)",
            "exam_type": "SAT",
            "section": "Reading & Writing + Math",
            "difficulty": "Medium",
            "duration_minutes": 20,
            "description": "Đề thi rút gọn chuẩn Digital SAT gồm Reading & Writing và Math, quy đổi thang điểm 400–1600.",
            "questions": [
                {
                    "id": "sat_q1",
                    "type": "mcq",
                    "skill": "Reading & Writing — Words in Context",
                    "passage": "Marine biologist Dr. Elena Rostova argued that coral reefs are far more ________ than previously assumed: after severe bleaching events in 2023, several shallow-water colonies regenerated within eighteen months.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. resilient", "B. fragile", "C. obsolete", "D. uniform"],
                    "correct_answer": "A",
                    "explanation": "'Resilient' means able to recover quickly from difficult conditions, matching the evidence that reefs regenerated within 18 months."
                },
                {
                    "id": "sat_q2",
                    "type": "mcq",
                    "skill": "Reading & Writing — Standard English Conventions",
                    "passage": "Developed in 1969 by computer scientists at UCLA and Stanford, ARPANET laid the technical foundation for the modern ________ packet-switching architecture enabled independent networks to communicate reliably.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. internet, its", "B. internet; its", "C. internet its", "D. internet, which its"],
                    "correct_answer": "B",
                    "explanation": "Two independent clauses must be joined with a semicolon (';') rather than a comma splice."
                },
                {
                    "id": "sat_q3",
                    "type": "mcq",
                    "skill": "Math — Linear Equations",
                    "passage": "",
                    "prompt": "If 3(2x - 5) = 4x + 7, what is the value of x?",
                    "options": ["A. 6", "B. 9", "C. 11", "D. 14"],
                    "correct_answer": "C",
                    "explanation": "6x - 15 = 4x + 7 => 2x = 22 => x = 11."
                },
                {
                    "id": "sat_q4",
                    "type": "mcq",
                    "skill": "Math — Quadratic Functions",
                    "passage": "",
                    "prompt": "The function f(x) = x² - 8x + 19 reaches its minimum value at x = h. What is f(h)?",
                    "options": ["A. 3", "B. 4", "C. 11", "D. 19"],
                    "correct_answer": "A",
                    "explanation": "Vertex x = -b/(2a) = 4. Therefore f(4) = 16 - 32 + 19 = 3."
                },
                {
                    "id": "sat_q5",
                    "type": "mcq",
                    "skill": "Math — Probability & Data Analysis",
                    "passage": "A university survey of 200 students found that 120 study Python, 90 study Economics, and 40 study both.",
                    "prompt": "If a student is selected at random from the 200 surveyed, what is the probability that the student studies neither Python nor Economics?",
                    "options": ["A. 0.15", "B. 0.20", "C. 0.25", "D. 0.30"],
                    "correct_answer": "A",
                    "explanation": "|P ∪ E| = 120 + 90 - 40 = 170. Neither = 30. Probability = 30/200 = 0.15."
                }
            ],
        },
        {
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
        },
    ]
