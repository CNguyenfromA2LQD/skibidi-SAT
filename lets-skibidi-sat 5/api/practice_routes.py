"""
Router cho phần LUYỆN TẬP. Gắn vào main.py bằng 2 dòng (xem HUONG_DAN_TICH_HOP.md):

    from practice_routes import create_practice_router
    app.include_router(create_practice_router(require_user, _check_ai_quota))
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import claude_client
import config
import database
import practice_ai
import practice_bank

ARTICLES_PER_USER_PER_DAY = int(os.getenv("ARTICLES_PER_USER_PER_DAY", "5"))


class GenerateArticleRequest(BaseModel):
    exam: str = Field(pattern="^(SAT|IELTS)$")
    topic: str = Field(min_length=1, max_length=60)
    level: str = Field(default="", max_length=40)
    focus: str = Field(default="", max_length=200)
    language: str = "vi"


class FeedbackRequest(BaseModel):
    source: str = Field(pattern="^(exercise|article)$")
    source_id: str = Field(min_length=1, max_length=80)
    item_id: str = Field(min_length=1, max_length=80)
    response: str = Field(min_length=3, max_length=6000)
    language: str = "vi"


# ---------------------------------------------------------------- lưu bài đọc AI
def _ensure_table() -> None:
    conn = database.get_conn()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS practice_articles (
               id TEXT PRIMARY KEY, exam TEXT NOT NULL, topic TEXT NOT NULL, title TEXT NOT NULL,
               data_json TEXT NOT NULL, created_by INTEGER, created_at TEXT NOT NULL)"""
    )
    conn.commit()
    conn.close()


def _db_articles() -> List[Dict[str, Any]]:
    _ensure_table()
    conn = database.get_conn()
    rows = conn.execute("SELECT data_json FROM practice_articles ORDER BY created_at DESC LIMIT 200").fetchall()
    conn.close()
    return [json.loads(r["data_json"]) for r in rows]


def _find_article(aid: str) -> Optional[Dict[str, Any]]:
    for a in practice_bank.static_articles():
        if a["id"] == aid:
            return a
    _ensure_table()
    conn = database.get_conn()
    row = conn.execute("SELECT data_json FROM practice_articles WHERE id = ?", (aid,)).fetchone()
    conn.close()
    return json.loads(row["data_json"]) if row else None


def _topic_name(exam: str, topic: str) -> str:
    if exam == "SAT":
        for t in practice_bank.SAT_TOPICS:
            if t["id"] == topic:
                return t["name_en"]
    names = {"environment": "Environment", "education": "Education", "technology": "Technology", "health": "Health",
             "work": "Work and the Economy", "society": "Society and Urban Life", "science": "Science and Research"}
    return names.get(topic, topic.replace("_", " ").title())


IELTS_ARTICLE_TOPICS = ["environment", "education", "technology", "health", "work", "society", "science"]


# ---------------------------------------------------------------- router
def create_practice_router(require_user: Callable, check_quota: Callable) -> APIRouter:
    router = APIRouter()
    public_js = os.path.join(config.ROOT_DIR, "public", "practice.js")

    @router.get("/practice.js")
    def practice_js():
        # Phục vụ file frontend qua FastAPI để chạy giống nhau ở local và trên Vercel
        if not os.path.exists(public_js):
            raise HTTPException(status_code=404, detail="practice.js not found")
        return FileResponse(public_js, media_type="application/javascript")

    @router.get("/api/practice/catalog")
    def catalog(_user: Dict[str, Any] = Depends(require_user)):
        exercises = practice_bank.all_exercises()
        articles = practice_bank.static_articles() + _db_articles()
        sat_topics = []
        for t in practice_bank.SAT_TOPICS:
            sat_topics.append(dict(t,
                exercises=[practice_bank.summary(e) for e in exercises if e["exam"] == "SAT" and e.get("topic") == t["id"]],
                articles=[practice_bank.summary(a) for a in articles if a["exam"] == "SAT" and a.get("topic") == t["id"]]))
        ielts_skills = []
        for s in practice_bank.IELTS_SKILLS:
            ielts_skills.append(dict(s, exercises=[practice_bank.summary(e) for e in exercises
                                                   if e["exam"] == "IELTS" and e.get("skill") == s["id"]]))
        return {
            "sat": {"topics": sat_topics},
            "ielts": {"skills": ielts_skills,
                      "article_topics": IELTS_ARTICLE_TOPICS,
                      "articles": [practice_bank.summary(a) for a in articles if a["exam"] == "IELTS"]},
            "ai_enabled": bool(config.CLAUDE_API_KEY),
        }

    @router.get("/api/practice/exercise/{eid}")
    def get_exercise(eid: str, _user: Dict[str, Any] = Depends(require_user)):
        for e in practice_bank.all_exercises():
            if e["id"] == eid:
                return {"exercise": e}
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    @router.get("/api/practice/article/{aid}")
    def get_article(aid: str, _user: Dict[str, Any] = Depends(require_user)):
        art = _find_article(aid)
        if not art:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài đọc (bài AI có thể đã bị xoá khi server khởi động lại).")
        return {"article": art}

    @router.post("/api/practice/articles/generate")
    async def generate(payload: GenerateArticleRequest, user: Dict[str, Any] = Depends(require_user)):
        check_quota(user)
        _ensure_table()
        if user.get("role") != "admin":
            since = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
            conn = database.get_conn()
            n = conn.execute("SELECT COUNT(*) AS c FROM practice_articles WHERE created_by = ? AND created_at > ?",
                             (user["id"], since)).fetchone()["c"]
            conn.close()
            if n >= ARTICLES_PER_USER_PER_DAY:
                raise HTTPException(status_code=429, detail=f"Mỗi ngày bạn tạo được tối đa {ARTICLES_PER_USER_PER_DAY} bài đọc AI.")
        level = payload.level or ("Hard" if payload.exam == "SAT" else "Band 6.5–7.5")
        try:
            art = await practice_ai.generate_article(payload.exam, _topic_name(payload.exam, payload.topic),
                                                     level, payload.focus, payload.language)
        except claude_client.ClaudeError as exc:
            raise HTTPException(status_code=503, detail=str(exc))
        art["topic"] = payload.topic
        art["created_at"] = datetime.now(timezone.utc).isoformat()
        conn = database.get_conn()
        conn.execute("INSERT INTO practice_articles (id, exam, topic, title, data_json, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (art["id"], art["exam"], art["topic"], art["title"], json.dumps(art, ensure_ascii=False), user["id"], art["created_at"]))
        conn.commit()
        conn.close()
        return {"article": art}

    @router.post("/api/practice/feedback")
    async def feedback(payload: FeedbackRequest, user: Dict[str, Any] = Depends(require_user)):
        check_quota(user)
        if payload.source == "exercise":
            container = next((e for e in practice_bank.all_exercises() if e["id"] == payload.source_id), None)
            items = (container or {}).get("items", [])
        else:
            container = _find_article(payload.source_id)
            items = (container or {}).get("questions", [])
        if not container:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài.")
        item = next((i for i in items if i.get("id") == payload.item_id and i.get("type") == "open"), None)
        if not item:
            raise HTTPException(status_code=404, detail="Không tìm thấy câu hỏi tự luận.")

        # Ngữ cảnh: đoạn văn + bảng số liệu (nếu có) để AI đối chiếu
        context_parts = list(container.get("paragraphs") or [])
        table = item.get("table")
        if table:
            context_parts.append(json.dumps(table, ensure_ascii=False))
        if item.get("context"):
            context_parts.append(item["context"])
        words = len(re.findall(r"\b\w+\b", payload.response))
        if item.get("kind") in ("ielts_task2", "ielts_task1", "opinion") and words < 50:
            raise HTTPException(status_code=400, detail="Bài viết quá ngắn để AI chấm (cần ít nhất 50 từ).")
        try:
            fb = await practice_ai.feedback_open(item.get("kind", "short"), item["prompt"], payload.response,
                                                 "\n\n".join(context_parts), payload.language)
        except claude_client.ClaudeError as exc:
            raise HTTPException(status_code=503, detail=str(exc))
        fb["word_count"] = words
        return {"feedback": fb}

    return router
