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
import github_store
import practice_ai
import practice_bank

ARTICLES_PER_USER_PER_DAY = int(os.getenv("ARTICLES_PER_USER_PER_DAY", "5"))
# Bài vừa "Bỏ lưu" nhưng vẫn còn trong practice_articles.json cho tới khi Vercel deploy xong -> ẩn ngay
_RECENTLY_UNSAVED: set = set()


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
    article: Optional[Dict[str, Any]] = None  # bản sao bài đã lưu trên trình duyệt (khi server không còn bài)


class SaveArticleRequest(BaseModel):
    article: Optional[Dict[str, Any]] = None  # gửi kèm khi server đã mất bài (VD: vừa khởi động lại)


# ---------------------------------------------------------------- lưu bài đọc AI
def _ensure_table() -> None:
    conn = database.get_conn()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS practice_articles (
               id TEXT PRIMARY KEY, exam TEXT NOT NULL, topic TEXT NOT NULL, title TEXT NOT NULL,
               data_json TEXT NOT NULL, created_by INTEGER, created_at TEXT NOT NULL)"""
    )
    # Migration: cột "saved". Bài AI mới tạo có saved = 0 (chưa lưu), chỉ hiện trong danh sách khi bấm Lưu.
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(practice_articles)").fetchall()}
    if "saved" not in cols:
        conn.execute("ALTER TABLE practice_articles ADD COLUMN saved INTEGER NOT NULL DEFAULT 0")
        conn.execute("UPDATE practice_articles SET saved = 1")  # bài tạo trước khi có tính năng này: giữ như cũ
    conn.commit()
    conn.close()


def _db_articles(saved_only: bool = True) -> List[Dict[str, Any]]:
    _ensure_table()
    conn = database.get_conn()
    sql = "SELECT data_json, saved FROM practice_articles"
    if saved_only:
        sql += " WHERE saved = 1"
    rows = conn.execute(sql + " ORDER BY created_at DESC LIMIT 200").fetchall()
    conn.close()
    out = []
    for r in rows:
        a = json.loads(r["data_json"])
        a["saved"] = bool(r["saved"])
        out.append(a)
    return out


def _all_listed_articles() -> List[Dict[str, Any]]:
    """Bài mẫu + bài đã lưu vĩnh viễn (file JSON) + bài đã lưu trong DB; bỏ trùng theo id."""
    seen, out = set(), []
    for a in practice_bank.static_articles():
        if a["id"] in _RECENTLY_UNSAVED:
            continue
        if a.get("origin", "seed") != "seed":
            a["saved"] = True
        seen.add(a["id"]); out.append(a)
    for a in _db_articles():
        if a["id"] not in seen:
            seen.add(a["id"]); out.append(a)
    return out


def _clean_client_article(art: Optional[Dict[str, Any]], aid: str) -> Optional[Dict[str, Any]]:
    """Kiểm tra sơ bộ bản sao bài đọc gửi từ trình duyệt trước khi dùng/lưu."""
    if not isinstance(art, dict) or art.get("id") != aid or not aid.startswith("ai_"):
        return None
    if len(json.dumps(art, ensure_ascii=False)) > 120_000:
        return None
    if not isinstance(art.get("paragraphs"), list) or not isinstance(art.get("questions"), list):
        return None
    if art.get("exam") not in ("SAT", "IELTS"):
        return None
    return art


def _find_article(aid: str) -> Optional[Dict[str, Any]]:
    for a in practice_bank.static_articles():
        if a["id"] == aid:
            return a
    _ensure_table()
    conn = database.get_conn()
    row = conn.execute("SELECT data_json, saved FROM practice_articles WHERE id = ?", (aid,)).fetchone()
    conn.close()
    if not row:
        return None
    art = json.loads(row["data_json"])
    art["saved"] = bool(row["saved"])
    return art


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
        articles = _all_listed_articles()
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
            "saved_articles": [dict(practice_bank.summary(a), saved=True) for a in articles if a.get("saved")],
            "ai_enabled": bool(config.CLAUDE_API_KEY),
            "durable_save": github_store.enabled(),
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
            raise HTTPException(status_code=404, detail="Không tìm thấy bài đọc (bài AI chưa lưu có thể đã bị xoá khi server khởi động lại).")
        if art.get("origin", "seed") != "seed" and "saved" not in art:
            art["saved"] = aid not in _RECENTLY_UNSAVED  # nằm trong practice_articles.json = đã lưu vĩnh viễn
        return {"article": art}

    @router.post("/api/practice/articles/{aid}/save")
    async def save_article(aid: str, payload: SaveArticleRequest, user: Dict[str, Any] = Depends(require_user)):
        art = _find_article(aid) or _clean_client_article(payload.article, aid)
        if not art:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài đọc để lưu.")
        if art.get("origin", "seed") == "seed":
            return {"saved": True, "durable": True}  # bài mẫu luôn có sẵn
        art = {k: v for k, v in art.items() if k != "saved"}
        _RECENTLY_UNSAVED.discard(aid)
        _ensure_table()
        conn = database.get_conn()
        conn.execute(
            """INSERT INTO practice_articles (id, exam, topic, title, data_json, created_by, created_at, saved)
               VALUES (?, ?, ?, ?, ?, ?, ?, 1)
               ON CONFLICT(id) DO UPDATE SET saved = 1""",
            (art["id"], art["exam"], art.get("topic", ""), art.get("title", ""), json.dumps(art, ensure_ascii=False),
             user["id"], art.get("created_at") or datetime.now(timezone.utc).isoformat()))
        conn.commit()
        conn.close()
        durable, warning = False, ""
        if github_store.enabled():
            try:
                await github_store.add_article(art)
                durable = True
            except github_store.GitHubStoreError as exc:
                warning = str(exc)
        return {"saved": True, "durable": durable, "warning": warning}

    @router.delete("/api/practice/articles/{aid}/save")
    async def unsave_article(aid: str, _user: Dict[str, Any] = Depends(require_user)):
        _RECENTLY_UNSAVED.add(aid)
        _ensure_table()
        conn = database.get_conn()
        conn.execute("UPDATE practice_articles SET saved = 0 WHERE id = ?", (aid,))
        conn.commit()
        conn.close()
        warning = ""
        in_file = any(a.get("id") == aid for a in practice_bank.load_extra_articles())
        if github_store.enabled() and aid.startswith("ai_"):
            try:
                await github_store.remove_article(aid)
            except github_store.GitHubStoreError as exc:
                warning = str(exc)
        elif in_file:
            warning = "Bài nằm trong practice_articles.json; hãy xoá thủ công trên GitHub hoặc cấu hình GITHUB_TOKEN."
        return {"saved": False, "warning": warning}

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
        # Lưu tạm (saved = 0): đủ để chấm câu tự luận, nhưng KHÔNG hiện trong danh sách cho tới khi bấm "Lưu bài".
        # Dọn bài chưa lưu quá 3 ngày.
        conn.execute("DELETE FROM practice_articles WHERE saved = 0 AND created_at < ?",
                     ((datetime.now(timezone.utc) - timedelta(days=3)).isoformat(),))
        conn.execute("INSERT INTO practice_articles (id, exam, topic, title, data_json, created_by, created_at, saved) VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
                     (art["id"], art["exam"], art["topic"], art["title"], json.dumps(art, ensure_ascii=False), user["id"], art["created_at"]))
        conn.commit()
        conn.close()
        art["saved"] = False
        return {"article": art}

    @router.post("/api/practice/feedback")
    async def feedback(payload: FeedbackRequest, user: Dict[str, Any] = Depends(require_user)):
        check_quota(user)
        if payload.source == "exercise":
            container = next((e for e in practice_bank.all_exercises() if e["id"] == payload.source_id), None)
            items = (container or {}).get("items", [])
        else:
            container = _find_article(payload.source_id) or _clean_client_article(payload.article, payload.source_id)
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
