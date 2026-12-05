"""
Quản trị nội dung cho Admin:
  1. TỪ VỰNG qua "AI pending": admin dán danh sách từ → Claude phân loại (SAT/IELTS, chủ đề) và soạn nghĩa,
     định nghĩa, ví dụ, từ đồng nghĩa/trái nghĩa, collocation, họ từ → nằm ở hàng chờ duyệt →
     admin sửa nếu cần rồi Duyệt → từ xuất hiện trong Kho từ vựng.
  2. ĐỀ THI: đồng bộ đề admin tạo/sửa/xoá vào custom_exams.json để không mất khi Vercel khởi động lại.

Lưu trữ:
  - Hàng chờ duyệt: chỉ trong DB (tạm thời; nên duyệt ngay sau khi tạo).
  - Từ đã duyệt / đề: DB (hiện ngay) + commit lên GitHub nếu đã cấu hình GITHUB_TOKEN (giữ vĩnh viễn).
"""
import asyncio
import json
import os
import random
import re
import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import claude_client
import config
import database
import github_store
import vocab_bank

MAX_WORDS_PER_DRAFT = int(os.getenv("ADMIN_VOCAB_MAX_WORDS", "30"))
WORDS_PER_AI_CALL = 12

_REMOVED_CUSTOM_WORDS: set = set()   # từ vừa xoá, ẩn ngay cả khi file trên server chưa được deploy lại


# =============================================================================
# DB
# =============================================================================
def ensure_tables() -> None:
    conn = database.get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS vocab_pending (
        id INTEGER PRIMARY KEY AUTOINCREMENT, word TEXT NOT NULL, data_json TEXT NOT NULL,
        created_by INTEGER, created_at TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS vocab_custom (
        id TEXT PRIMARY KEY, kind TEXT NOT NULL, data_json TEXT NOT NULL, created_at TEXT NOT NULL)""")
    conn.commit()
    conn.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _db_custom() -> Dict[str, List[Dict[str, Any]]]:
    ensure_tables()
    conn = database.get_conn()
    rows = conn.execute("SELECT kind, data_json FROM vocab_custom ORDER BY created_at").fetchall()
    conn.close()
    out = {"topics": [], "words": []}
    for r in rows:
        out["topics" if r["kind"] == "topic" else "words"].append(json.loads(r["data_json"]))
    return out


def current_vocab_topics() -> List[Dict[str, Any]]:
    """Kho từ vựng cho học viên: có sẵn + custom_vocab.json + từ vừa duyệt trong DB."""
    return vocab_bank.get_vocab_topics(extra=_db_custom(), removed_ids=_REMOVED_CUSTOM_WORDS)


def _topic_catalog() -> List[Dict[str, Any]]:
    """Mọi chủ đề (có sẵn + custom, kể cả chủ đề custom chưa có từ) kèm số từ."""
    keys = ("id", "exam", "icon", "name_vi", "name_en")
    out, seen = [], set()
    for t in current_vocab_topics():
        out.append({**{k: t[k] for k in keys}, "count": len(t["words"])})
        seen.add(t["id"])
    for t in vocab_bank.load_custom_file()["topics"] + _db_custom()["topics"]:
        if t.get("id") and t["id"] not in seen and t.get("exam") in ("SAT", "IELTS"):
            out.append({**{k: t.get(k) or t["id"] for k in keys}, "count": 0})
            seen.add(t["id"])
    return out


# =============================================================================
# AI soạn từ vựng
# =============================================================================
def _parse_words(text: str) -> List[str]:
    lines = [l.strip() for l in re.split(r"[\n;]+", text or "") if l.strip()]
    if len(lines) == 1 and "," in lines[0]:
        lines = [x.strip() for x in lines[0].split(",") if x.strip()]
    out, seen = [], set()
    for l in lines:
        l = re.sub(r"^\s*(\d+[.)]|[-•*])\s*", "", l).strip().strip('"\'')
        if l and len(l) <= 60 and l.lower() not in seen:
            seen.add(l.lower())
            out.append(l)
    return out


def _vocab_system(exam: str, topics: List[Dict[str, Any]]) -> str:
    topic_lines = "\n".join(f"- {t['id']} ({t['exam']}): {t['name_en']}" for t in topics if exam == "AUTO" or t["exam"] == exam)
    exam_rule = ("Decide for each item whether it fits SAT (academic reading vocabulary, Words in Context) or IELTS "
                 "(topic vocabulary and collocations for Writing/Speaking)." if exam == "AUTO"
                 else f"All items are for the {exam} exam.")
    return (
        "You are an expert lexicographer and test-prep teacher writing vocabulary entries for Vietnamese learners "
        "preparing for the SAT and IELTS. " + exam_rule + "\n"
        "Assign each item to the best-fitting topic id from this list:\n" + topic_lines + "\n"
        "Only if none fits reasonably, set topic_id to null and propose new_topic {name_en, name_vi, icon (one emoji)}.\n"
        "For each item return: input (exactly as given), word (corrected spelling / base form; keep multi-word phrases), "
        "exam ('SAT'|'IELTS'), topic_id, new_topic (or null), pos (n, v, adj, adv, phr v, idiom, phrase, or combinations like 'n/v'), "
        "meaning_vi (concise, natural Vietnamese; if several senses, give the sense most useful for the exam), "
        "definition_en (one learner-friendly sentence), example (one new, natural, exam-style English sentence using the word), "
        "synonyms (2-4), antonyms (0-3), collocations (2-4 natural collocations; essential for IELTS items), "
        "word_family (0-4 strings like 'resilience (n)'), level ('B1'|'B2'|'C1'|'C2'), "
        "note_vi (optional short Vietnamese tip: nuance, common mistake, or register; empty string if none), "
        "issue (null, or a short Vietnamese warning if the input is misspelled, not English, offensive, or too ambiguous).\n"
        "Be accurate: never invent meanings. Write Vietnamese with full diacritics.\n"
        'Return ONLY JSON: {"items": [ ... ]} with one item per input, in the same order.'
    )


def _clean_entry(raw: Dict[str, Any], exam: str, forced_topic: Optional[str], topics: Dict[str, Dict[str, Any]],
                 known: Dict[str, List[str]]) -> Dict[str, Any]:
    lst = lambda k, n: [str(x).strip() for x in (raw.get(k) or []) if str(x).strip()][:n]
    e = {
        "input": str(raw.get("input") or raw.get("word") or "")[:60],
        "word": str(raw.get("word") or raw.get("input") or "").strip()[:60],
        "exam": raw.get("exam") if raw.get("exam") in ("SAT", "IELTS") else (exam if exam in ("SAT", "IELTS") else "SAT"),
        "topic_id": raw.get("topic_id") or None,
        "new_topic": raw.get("new_topic") if isinstance(raw.get("new_topic"), dict) else None,
        "pos": str(raw.get("pos") or "")[:20],
        "meaning_vi": str(raw.get("meaning_vi") or "")[:200],
        "definition_en": str(raw.get("definition_en") or "")[:300],
        "example": str(raw.get("example") or "")[:400],
        "synonyms": lst("synonyms", 5), "antonyms": lst("antonyms", 4),
        "collocations": lst("collocations", 5), "word_family": lst("word_family", 5),
        "level": str(raw.get("level") or "")[:4],
        "note_vi": str(raw.get("note_vi") or "")[:300],
        "issue": str(raw.get("issue") or "")[:200] or None,
    }
    if forced_topic and forced_topic in topics:
        e["topic_id"], e["new_topic"], e["exam"] = forced_topic, None, topics[forced_topic]["exam"]
    if e["topic_id"] and e["topic_id"] not in topics:
        e["topic_id"] = None
    if e["topic_id"]:
        e["exam"] = topics[e["topic_id"]]["exam"]
        e["new_topic"] = None
    elif not e["new_topic"]:
        # AI không chọn được chủ đề -> gán chủ đề đầu tiên cùng kỳ thi để admin chọn lại
        e["topic_id"] = next((t["id"] for t in topics.values() if t["exam"] == e["exam"]), None)
    dup = known.get(e["word"].lower(), [])
    e["duplicate_in"] = dup
    return e


async def draft_vocab(text: str, exam: str, topic: Optional[str]) -> List[Dict[str, Any]]:
    words = _parse_words(text)
    if not words:
        raise HTTPException(status_code=400, detail="Chưa có từ nào. Nhập mỗi từ / cụm từ một dòng.")
    if len(words) > MAX_WORDS_PER_DRAFT:
        raise HTTPException(status_code=400, detail=f"Mỗi lần tối đa {MAX_WORDS_PER_DRAFT} từ.")
    topics_list = _topic_catalog()
    topics = {t["id"]: t for t in topics_list}
    known = vocab_bank.all_words_index()
    for w in _db_custom()["words"]:
        known.setdefault(str(w.get("word", "")).lower(), []).append(w.get("topic"))
    system = _vocab_system(exam, topics_list)

    async def one_chunk(chunk: List[str]) -> List[Dict[str, Any]]:
        data = await claude_client.ask_claude_json(system, {"items": chunk}, model=config.CLAUDE_MODEL, max_tokens=4000)
        items = data.get("items") if isinstance(data.get("items"), list) else []
        by_input = {str(i.get("input", "")).strip().lower(): i for i in items if isinstance(i, dict)}
        out = []
        for k, w in enumerate(chunk):
            raw = by_input.get(w.lower()) or (items[k] if k < len(items) and isinstance(items[k], dict) else {"input": w, "word": w, "issue": "AI không trả về mục này, hãy nhập tay."})
            raw.setdefault("input", w)
            out.append(_clean_entry(raw, exam, topic, topics, known))
        return out

    chunks = [words[i:i + WORDS_PER_AI_CALL] for i in range(0, len(words), WORDS_PER_AI_CALL)]
    try:
        results = await asyncio.gather(*[one_chunk(c) for c in chunks])
    except claude_client.ClaudeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return [e for r in results for e in r]


# =============================================================================
# Duyệt
# =============================================================================
def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:30] or "topic"


def _materialize(entry: Dict[str, Any], new_topics: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Chuyển 1 mục đang chờ thành bản ghi từ vựng chính thức; tạo chủ đề mới nếu cần."""
    topic_id = entry.get("topic_id")
    if not topic_id:
        nt = entry.get("new_topic") or {}
        name_en = str(nt.get("name_en") or "Other").strip()[:40]
        topic_id = f"{entry['exam'].lower()}_c_{_slug(name_en)}"
        existing = {t["id"] for t in _topic_catalog()}
        if topic_id not in existing and topic_id not in new_topics:
            new_topics[topic_id] = {"id": topic_id, "exam": entry["exam"], "icon": str(nt.get("icon") or "📌")[:4],
                                    "name_en": name_en, "name_vi": str(nt.get("name_vi") or name_en)[:40], "created_at": _now()}
    return {
        "id": f"cv_{int(time.time() * 1000)}_{random.randint(100, 999)}",
        "topic": topic_id, "word": entry["word"], "pos": entry.get("pos", ""),
        "meaning_vi": entry.get("meaning_vi", ""), "definition_en": entry.get("definition_en", ""),
        "example": entry.get("example", ""), "synonyms": entry.get("synonyms", []), "antonyms": entry.get("antonyms", []),
        "collocations": entry.get("collocations", []), "word_family": entry.get("word_family", []),
        "level": entry.get("level", ""), "note_vi": entry.get("note_vi", ""), "added_at": _now(),
    }


# =============================================================================
# Đồng bộ đề thi
# =============================================================================
def load_custom_exams() -> List[Dict[str, Any]]:
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_exams.json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


EXAM_FIELDS = ("title", "exam_type", "section", "difficulty", "duration_minutes", "description", "is_published", "mode", "questions")


async def sync_exam(exam: Optional[Dict[str, Any]], old_title: Optional[str] = None) -> Dict[str, Any]:
    """exam=None nghĩa là xoá đề có tiêu đề old_title. Trả về {durable, warning}."""
    if not github_store.enabled():
        return {"durable": False, "warning": "Chưa cấu hình GITHUB_TOKEN nên đề chỉ lưu tạm, sẽ mất khi server khởi động lại."}
    builtin = set(database.builtin_seed_titles())

    def change(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        drop = {t for t in (old_title, exam and exam.get("title")) if t}
        items = [i for i in items if i.get("title") not in drop]
        if old_title and old_title in builtin and (exam is None or exam.get("title") != old_title):
            items.append({"title": old_title, "deleted": True})   # ẩn đề có sẵn bị xoá / đổi tên
        if exam is not None:
            items.append({k: exam.get(k) for k in EXAM_FIELDS})
        return items

    title = (exam or {}).get("title") or old_title or ""
    try:
        await github_store.update_json(github_store.EXAMS_FILE, change,
                                       ("Xoá đề: " if exam is None else "Lưu đề: ") + title[:60])
        return {"durable": True, "warning": ""}
    except github_store.GitHubStoreError as exc:
        return {"durable": False, "warning": str(exc)}


# =============================================================================
# Router
# =============================================================================
class DraftRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    exam: str = Field(default="AUTO", pattern="^(AUTO|SAT|IELTS)$")
    topic: str = Field(default="", max_length=60)


class PendingUpdate(BaseModel):
    data: Dict[str, Any]


class ApproveRequest(BaseModel):
    ids: List[int] = Field(min_length=1, max_length=100)


def create_admin_router(require_admin: Callable) -> APIRouter:
    router = APIRouter()
    admin_js = os.path.join(config.ROOT_DIR, "public", "admin.js")

    @router.get("/admin.js")
    def serve_admin_js():
        if not os.path.exists(admin_js):
            raise HTTPException(status_code=404, detail="admin.js not found")
        return FileResponse(admin_js, media_type="application/javascript")

    @router.get("/api/admin/vocab/topics")
    def topics(_a: Dict[str, Any] = Depends(require_admin)):
        return {"topics": _topic_catalog(), "durable_save": github_store.enabled()}

    @router.post("/api/admin/vocab/draft")
    async def draft(payload: DraftRequest, admin: Dict[str, Any] = Depends(require_admin)):
        ensure_tables()
        entries = await draft_vocab(payload.text, payload.exam, payload.topic or None)
        conn = database.get_conn()
        for e in entries:
            conn.execute("INSERT INTO vocab_pending (word, data_json, created_by, created_at) VALUES (?, ?, ?, ?)",
                         (e["word"], json.dumps(e, ensure_ascii=False), admin["id"], _now()))
        conn.commit()
        conn.close()
        return pending(admin)

    @router.get("/api/admin/vocab/pending")
    def pending(_a: Dict[str, Any] = Depends(require_admin)):
        ensure_tables()
        conn = database.get_conn()
        rows = conn.execute("SELECT id, data_json, created_at FROM vocab_pending ORDER BY id").fetchall()
        conn.close()
        return {"pending": [dict(json.loads(r["data_json"]), pid=r["id"], created_at=r["created_at"]) for r in rows]}

    @router.put("/api/admin/vocab/pending/{pid}")
    def update_pending(pid: int, payload: PendingUpdate, _a: Dict[str, Any] = Depends(require_admin)):
        ensure_tables()
        conn = database.get_conn()
        row = conn.execute("SELECT data_json FROM vocab_pending WHERE id = ?", (pid,)).fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Không tìm thấy mục chờ duyệt.")
        cur = json.loads(row["data_json"])
        allowed = ("word", "exam", "topic_id", "new_topic", "pos", "meaning_vi", "definition_en", "example", "synonyms",
                   "antonyms", "collocations", "word_family", "level", "note_vi")
        for k in allowed:
            if k in payload.data:
                v = payload.data[k]
                if k in ("synonyms", "antonyms", "collocations", "word_family"):
                    v = [s.strip() for s in (v.split(",") if isinstance(v, str) else v or []) if str(s).strip()][:6]
                cur[k] = v
        if cur.get("topic_id"):
            cur["new_topic"] = None
        conn.execute("UPDATE vocab_pending SET word = ?, data_json = ? WHERE id = ?",
                     (cur.get("word", ""), json.dumps(cur, ensure_ascii=False), pid))
        conn.commit()
        conn.close()
        return {"item": dict(cur, pid=pid)}

    @router.delete("/api/admin/vocab/pending/{pid}")
    def reject(pid: int, _a: Dict[str, Any] = Depends(require_admin)):
        ensure_tables()
        conn = database.get_conn()
        conn.execute("DELETE FROM vocab_pending WHERE id = ?", (pid,))
        conn.commit()
        conn.close()
        return {"status": "rejected"}

    @router.post("/api/admin/vocab/approve")
    async def approve(payload: ApproveRequest, _a: Dict[str, Any] = Depends(require_admin)):
        ensure_tables()
        conn = database.get_conn()
        marks = ",".join("?" * len(payload.ids))
        rows = conn.execute(f"SELECT id, data_json FROM vocab_pending WHERE id IN ({marks})", payload.ids).fetchall()
        new_topics: Dict[str, Dict[str, Any]] = {}
        words = []
        for r in rows:
            e = json.loads(r["data_json"])
            if not e.get("word") or not e.get("meaning_vi"):
                continue
            words.append(_materialize(e, new_topics))
        if not words:
            conn.close()
            raise HTTPException(status_code=400, detail="Không có mục hợp lệ để duyệt (cần có từ và nghĩa tiếng Việt).")
        for t in new_topics.values():
            conn.execute("INSERT OR IGNORE INTO vocab_custom (id, kind, data_json, created_at) VALUES (?, 'topic', ?, ?)",
                         (t["id"], json.dumps(t, ensure_ascii=False), _now()))
        for w in words:
            conn.execute("INSERT INTO vocab_custom (id, kind, data_json, created_at) VALUES (?, 'word', ?, ?)",
                         (w["id"], json.dumps(w, ensure_ascii=False), _now()))
        conn.execute(f"DELETE FROM vocab_pending WHERE id IN ({marks})", payload.ids)
        conn.commit()
        conn.close()

        durable, warning = False, ""
        if github_store.enabled():
            def change(data: Dict[str, Any]) -> Dict[str, Any]:
                tids = {t.get("id") for t in data.get("topics", [])}
                data.setdefault("topics", []).extend(t for t in new_topics.values() if t["id"] not in tids)
                data.setdefault("words", []).extend(words)
                return data
            try:
                await github_store.update_json(github_store.VOCAB_FILE, change,
                                               f"Thêm {len(words)} từ vựng: " + ", ".join(w["word"] for w in words)[:80],
                                               empty={"topics": [], "words": []})
                durable = True
            except github_store.GitHubStoreError as exc:
                warning = str(exc)
        else:
            warning = "Chưa cấu hình GITHUB_TOKEN nên từ mới chỉ lưu tạm, sẽ mất khi server khởi động lại."
        return {"approved": len(words), "new_topics": list(new_topics.values()), "durable": durable, "warning": warning}

    @router.get("/api/admin/vocab/custom")
    def custom_list(_a: Dict[str, Any] = Depends(require_admin)):
        names = {t["id"]: t for t in _topic_catalog()}
        items = []
        for t in current_vocab_topics():
            for w in t["words"]:
                if w.get("custom"):
                    items.append(dict(w, topic=t["id"], topic_name=names.get(t["id"], {}).get("name_vi", t["id"]), exam=t["exam"]))
        return {"words": items}

    @router.delete("/api/admin/vocab/custom/{wid}")
    async def custom_delete(wid: str, _a: Dict[str, Any] = Depends(require_admin)):
        ensure_tables()
        _REMOVED_CUSTOM_WORDS.add(wid)
        conn = database.get_conn()
        conn.execute("DELETE FROM vocab_custom WHERE id = ? AND kind = 'word'", (wid,))
        conn.commit()
        conn.close()
        warning = ""
        if github_store.enabled():
            def change(data: Dict[str, Any]) -> Dict[str, Any]:
                data["words"] = [w for w in data.get("words", []) if w.get("id") != wid]
                return data
            try:
                await github_store.update_json(github_store.VOCAB_FILE, change, f"Xoá từ vựng {wid}", empty={"topics": [], "words": []})
            except github_store.GitHubStoreError as exc:
                warning = str(exc)
        return {"status": "deleted", "warning": warning}

    return router
