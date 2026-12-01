"""
AI cho phần Luyện tập:
  1. generate_article : Claude tìm 2–4 nguồn học thuật/uy tín bằng công cụ web search, rồi VIẾT MỚI một bài đọc
                        (không chép nguyên văn) + câu hỏi cuối bài. Nguồn được liệt kê ở cuối bài.
  2. feedback_open    : nhận xét câu trả lời tự luận (câu ngắn, bài luận IELTS Task 1/2, paraphrase).

Web search tính phí riêng: khoảng $10 / 1.000 lượt tìm (cộng token). Mỗi bài đọc dùng tối đa ARTICLE_MAX_SEARCHES lượt.
Nếu tổ chức của bạn tắt web search trong Claude Console, code tự chuyển sang viết từ kiến thức của model (không có nguồn).
"""
import json
import os
import random
import re
import time
from typing import Any, Dict, List, Optional, Tuple

import httpx

import claude_client
import config
import practice_bank

ARTICLE_TIMEOUT = float(os.getenv("ARTICLE_TIMEOUT_SECONDS", "110"))
ARTICLE_MAX_SEARCHES = int(os.getenv("ARTICLE_MAX_SEARCHES", "4"))
WEB_SEARCH_TOOL = os.getenv("WEB_SEARCH_TOOL_VERSION", "web_search_20250305")  # bản cơ bản, chạy với mọi model


def _lang_line(lang: str) -> str:
    return ("Write explanations and feedback in natural Vietnamese (keep English quotes/terms in English)."
            if lang == "vi" else "Write explanations and feedback in clear English.")


# =============================================================================
# 1. SINH BÀI ĐỌC
# =============================================================================
def _article_system(exam: str, topic_name: str, level: str, lang: str) -> str:
    common = (
        "You are an expert reading-materials writer for Vietnamese students preparing for the SAT and IELTS.\n"
        "STEP 1 — Use the web_search tool to find 2-4 reputable sources on the requested topic: university pages, "
        "peer-reviewed journals or their summaries, government or international agencies, and established science or "
        "economics outlets. Prefer recent research and avoid low-quality blogs.\n"
        "STEP 2 — Write a NEW, original article that synthesises those sources. Paraphrase; never copy sentences; "
        "quote at most 10 words in total. Report findings accurately with appropriate hedging, and attribute "
        "claims ('a 2023 review found…') instead of stating contested ideas as fact. Do not invent numbers.\n"
        f"Topic area: {topic_name}. Target level: {level}. Length: 450-650 words in 5-6 paragraphs.\n"
    )
    if exam == "SAT":
        qspec = (
            "Style: dense, precise academic prose like an SAT/AP passage, with 1-2 sentences that present a "
            "counterpoint or limitation.\n"
            "QUESTIONS: 4 'choice' items in Digital SAT style — main idea/purpose, words in context, inference, and "
            "text structure or command of evidence. Each has exactly 4 options formatted 'A. ...' to 'D. ...', "
            "exactly one defensible answer (answer = the letter), and option_notes explaining every option. "
            "Never refer to option letters inside explanation or notes text. Then 2 'open' items: one with kind "
            "'short' (explain/analyse something in the article in 2-3 sentences), and one with kind 'opinion': an "
            "IELTS Writing Task 2 style prompt related to the article's issue, min_words 250.\n"
        )
    else:
        qspec = (
            "Style: like an IELTS Academic Reading passage (clear, informative, moderately formal).\n"
            "QUESTIONS: 5 'choice' items of type True/False/Not Given with options exactly "
            "[\"TRUE\",\"FALSE\",\"NOT GIVEN\"] and answer equal to one of them (include at least one of each answer); "
            "3 'gap' items for sentence completion using words copied exactly from the article, with the word limit "
            "stated in the prompt (e.g. '(NO MORE THAN TWO WORDS)'), the blank written as ______, and 'accept' "
            "listing acceptable answers; then 1 'open' item with kind 'ielts_task2': a Task 2 essay prompt on the "
            "article's issue, min_words 250.\n"
        )
    shape = (
        "Return ONLY one JSON object, no markdown fences, with keys:\n"
        "title (string), level (string), reading_minutes (integer), paragraphs (array of strings), "
        "glossary (array of 5-8 objects {word, meaning} where meaning is Vietnamese), "
        "sources (array of objects {title, url} — ONLY pages you actually found with web_search), "
        "questions (array; each item has id ('q1','q2',...), type ('choice'|'gap'|'open'), prompt, and: "
        "choice -> options, answer, explanation, option_notes; gap -> accept (array), explanation; "
        "open -> kind, min_words).\n" + _lang_line(lang)
    )
    return common + qspec + shape


async def _post(body: Dict[str, Any]) -> Tuple[int, Dict[str, Any], str]:
    headers = {"x-api-key": config.CLAUDE_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"}
    async with httpx.AsyncClient(timeout=ARTICLE_TIMEOUT) as client:
        resp = await client.post(config.CLAUDE_API_URL, headers=headers, json=body)
    try:
        data = resp.json()
    except ValueError:
        data = {}
    return resp.status_code, data, resp.text[:600]


def _collect(blocks: List[Dict[str, Any]], found: Dict[str, str]) -> str:
    """Gom text của Claude + URL thật trả về từ web search (dùng để kiểm tra nguồn AI liệt kê)."""
    texts = []
    for b in blocks:
        if b.get("type") == "text":
            texts.append(b.get("text", ""))
            for c in b.get("citations") or []:
                if c.get("url"):
                    found.setdefault(c["url"], c.get("title") or c["url"])
        elif b.get("type") == "web_search_tool_result" and isinstance(b.get("content"), list):
            for r in b["content"]:
                if r.get("url"):
                    found.setdefault(r["url"], r.get("title") or r["url"])
    return "".join(texts)


async def generate_article(exam: str, topic_name: str, level: str, focus: str, lang: str) -> Dict[str, Any]:
    if not config.CLAUDE_API_KEY:
        raise claude_client.ClaudeError("Chưa cấu hình CLAUDE_API_KEY.")
    exam = "IELTS" if exam.upper() == "IELTS" else "SAT"
    user_msg = f"Write a {exam} reading article about: {topic_name}."
    if focus.strip():
        user_msg += f" Specific focus requested by the student: {focus.strip()[:200]}."
    user_msg += " Pick an interesting, specific angle grounded in real research."

    messages: List[Dict[str, Any]] = [{"role": "user", "content": user_msg}]
    body: Dict[str, Any] = {
        "model": config.CLAUDE_MODEL,
        "max_tokens": 7000,
        "system": _article_system(exam, topic_name, level, lang),
        "messages": messages,
        "tools": [{"type": WEB_SEARCH_TOOL, "name": "web_search", "max_uses": ARTICLE_MAX_SEARCHES}],
    }
    found: Dict[str, str] = {}
    origin = "ai_web"
    text = ""
    try:
        for _ in range(3):  # xử lý stop_reason = "pause_turn" (lượt tìm kiếm dài bị tạm dừng)
            status, data, raw = await _post(body)
            if status == 400 and "web search" in raw.lower():
                # Web search bị tắt cho tổ chức -> viết từ kiến thức của model, không có nguồn
                body.pop("tools", None)
                origin = "ai_knowledge"
                status, data, raw = await _post(body)
            if status != 200:
                print(f"[practice_ai] HTTP {status}: {raw}")
                raise claude_client.ClaudeError(f"Claude API trả lỗi HTTP {status}.")
            text += _collect(data.get("content", []), found)
            if data.get("stop_reason") != "pause_turn":
                break
            messages.append({"role": "assistant", "content": data["content"]})
    except httpx.TimeoutException as exc:
        raise claude_client.ClaudeError("Tạo bài đọc mất quá lâu. Hãy thử lại, hoặc tăng maxDuration trong vercel.json.") from exc

    art = claude_client.parse_json(text[text.find("{"):] if "{" in text else text)
    return _clean_article(art, exam, found, origin, level)


def _clean_article(art: Dict[str, Any], exam: str, found: Dict[str, str], origin: str, level: str) -> Dict[str, Any]:
    paragraphs = [str(p).strip() for p in art.get("paragraphs", []) if str(p).strip()]
    if len(paragraphs) < 3:
        raise claude_client.ClaudeError("AI trả về bài đọc quá ngắn, vui lòng thử lại.")

    # Chỉ giữ nguồn có URL nằm trong kết quả web search thật (chống "bịa" link)
    found_norm = {u.rstrip("/"): t for u, t in found.items()}
    sources = []
    for s in art.get("sources", []) or []:
        url = str((s or {}).get("url", "")).strip()
        if url and url.rstrip("/") in found_norm:
            sources.append({"title": str(s.get("title") or found_norm[url.rstrip("/")])[:200], "url": url})
    if not sources and origin == "ai_web":
        origin = "ai_web_unverified"

    questions = []
    for i, q in enumerate(art.get("questions", []) or []):
        if not isinstance(q, dict) or q.get("type") not in ("choice", "gap", "open") or not q.get("prompt"):
            continue
        q = dict(q)
        q["id"] = f"q{i + 1}"
        if q["type"] == "choice":
            if not isinstance(q.get("options"), list) or len(q["options"]) < 2:
                continue
        if q["type"] == "gap":
            q["accept"] = [str(a) for a in (q.get("accept") or []) if str(a).strip()]
            if not q["accept"]:
                continue
        if q["type"] == "open":
            q["kind"] = q.get("kind") if q.get("kind") in ("short", "opinion", "ielts_task2") else "short"
            q["min_words"] = int(q.get("min_words") or 0)
        questions.append(q)

    art_id = f"ai_{int(time.time())}_{random.randint(1000, 9999)}"
    out = {
        "id": art_id,
        "exam": exam,
        "origin": origin,
        "title": str(art.get("title", "Untitled"))[:200],
        "level": str(art.get("level") or level)[:40],
        "reading_minutes": int(art.get("reading_minutes") or max(3, round(sum(len(p.split()) for p in paragraphs) / 180))),
        "paragraphs": paragraphs,
        "glossary": [{"word": str(g.get("word", ""))[:60], "meaning": str(g.get("meaning", ""))[:120]}
                     for g in (art.get("glossary") or []) if isinstance(g, dict) and g.get("word")],
        "sources": sources,
        "questions": questions,
    }
    for q in out["questions"]:
        if q["type"] == "choice":
            q["id"] = art_id + "_" + q["id"]  # seed xáo trộn khác nhau giữa các bài
    out["questions"] = practice_bank.finalize_items(out["questions"])
    return out


# =============================================================================
# 2. NHẬN XÉT CÂU TỰ LUẬN
# =============================================================================
_KIND_SPEC = {
    "short": (
        "Evaluate a short written answer (2-4 sentences) to a reading-comprehension question about the passage. "
        "Judge accuracy against the passage first, then clarity. JSON keys: score (integer 0-10), verdict (one sentence), "
        "strengths (array), improvements (array), model_answer (a strong 2-3 sentence answer)."
    ),
    "paraphrase": (
        "The student paraphrased a sentence for IELTS Writing. Judge whether the meaning is preserved and whether "
        "vocabulary/structure were changed naturally and accurately. JSON keys: score (integer 0-10), "
        "keeps_meaning (boolean), feedback (2-3 sentences), better_version (one improved paraphrase)."
    ),
    "ielts_task2": (
        "Assess this IELTS Writing Task 2 essay as an experienced examiner using the public band descriptors. "
        "Be honest and specific; bands are estimates. JSON keys: overall_band (number in 0.5 steps), "
        "criteria (object with task_response, coherence_cohesion, lexical_resource, grammatical_range_accuracy — each "
        "{band, comment}), strengths (array), improvements (array of concrete actions), "
        "upgraded_sentences (array of 2-4 objects {original, improved} taken from the essay)."
    ),
    "ielts_task1": (
        "Assess this IELTS Academic Writing Task 1 report as an experienced examiner using the public band descriptors. "
        "Check for a clear overview, accurate data, and comparisons. JSON keys: overall_band (number in 0.5 steps), "
        "criteria (object with task_achievement, coherence_cohesion, lexical_resource, grammatical_range_accuracy — each "
        "{band, comment}), strengths (array), improvements (array), upgraded_sentences (array of {original, improved})."
    ),
}
_KIND_SPEC["opinion"] = _KIND_SPEC["ielts_task2"]


async def feedback_open(kind: str, prompt: str, response: str, context: str, lang: str) -> Dict[str, Any]:
    kind = kind if kind in _KIND_SPEC else "short"
    system = "You are a supportive but rigorous English teacher for Vietnamese learners. " + _KIND_SPEC[kind] + " " + _lang_line(lang)
    payload = {"task_prompt": prompt, "reference_passage_or_data": context[:6000], "student_response": response[:6000]}
    model = config.CLAUDE_MODEL if kind in ("ielts_task2", "ielts_task1", "opinion") else config.CLAUDE_FAST_MODEL
    data = await claude_client.ask_claude_json(system, payload, model=model, max_tokens=1800)
    data["kind"] = kind
    return data
