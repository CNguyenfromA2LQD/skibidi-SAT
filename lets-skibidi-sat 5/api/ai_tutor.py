"""
Gia sư AI (Claude) cho let's skibidi SAT.
Nguyên tắc: phần nào có đáp án cố định (chấm trắc nghiệm, quiz từ vựng) thì để CODE làm — nhanh,
miễn phí, chính xác 100%. Claude chỉ làm những việc cần ngôn ngữ/suy luận:
  1. explain_mistake   — chẩn đoán VÌ SAO học viên chọn sai (dựa trên lập luận của chính họ)
  2. similar_question  — sinh câu luyện thêm cùng dạng, cùng chủ đề
  3. vocab_deep_dive   — giải thích sâu 1 từ: sắc thái, word family, collocation, lỗi hay gặp
  4. check_sentence    — chấm câu học viên tự đặt với từ mới
"""
from typing import Any, Dict, Optional

import claude_client
import config


def _lang_line(lang: str) -> str:
    return (
        "Write every explanation in natural Vietnamese (keep English terms, quotes and example sentences in English)."
        if lang == "vi"
        else "Write every explanation in clear English."
    )


def _strip_question(q: Dict[str, Any]) -> Dict[str, Any]:
    keys = ("skill", "passage", "table", "prompt", "options", "correct_answer", "explanation")
    return {k: q.get(k) for k in keys if q.get(k)}


async def explain_mistake(question: Dict[str, Any], user_answer: str, user_reasoning: str, lang: str) -> Dict[str, Any]:
    system = (
        "You are a patient, precise Digital SAT Reading & Writing tutor. A student answered a question. "
        "The answer key is authoritative; never argue with it. Diagnose the student's specific thinking error, "
        "using their own reasoning if provided. JSON keys: "
        "diagnosis (1-3 sentences: what the student likely thought and where it went wrong), "
        "trap_type (short name of the trap, e.g. 'true but irrelevant', 'too extreme', 'outside the text', "
        "'wrong subject of verb', 'misread transition'), "
        "why_correct (2-3 sentences pointing to exact words in the passage), "
        "next_time (one concrete habit to avoid this trap). "
        + _lang_line(lang)
    )
    payload = {
        "question": _strip_question(question),
        "student_answer": user_answer or "(no answer)",
        "student_reasoning": (user_reasoning or "").strip()[:800] or "(not provided)",
    }
    return await claude_client.ask_claude_json(system, payload, model=config.CLAUDE_FAST_MODEL, max_tokens=900)


async def similar_question(question: Dict[str, Any], topic_hint: str, lang: str) -> Dict[str, Any]:
    system = (
        "You write original Digital SAT Reading & Writing practice questions that match College Board style exactly: "
        "a short passage (25-150 words), one question, four options A-D, exactly ONE defensible answer. "
        "Write a NEW question that tests the SAME skill as the example, on a DIFFERENT text about the same broad topic. "
        "Do not reuse the example's passage or facts. Do not invent precise statistics attributed to real named people; "
        "use generic descriptions ('a team of researchers') or clearly hypothetical data. "
        "Before answering, silently verify that exactly one option is correct and the others are clearly wrong. "
        "JSON keys: passage (string; use \\n for line breaks), prompt (string), "
        "options (array of 4 strings formatted 'A. ...','B. ...','C. ...','D. ...'), correct_answer ('A'|'B'|'C'|'D'), "
        "explanation (why the answer is right), option_notes (object mapping each letter to why it is right/wrong). "
        + _lang_line(lang)
        + " The passage, prompt and options must be in English."
    )
    payload = {"skill": question.get("skill"), "topic": topic_hint, "example_question": _strip_question(question)}
    data = await claude_client.ask_claude_json(system, payload, model=config.CLAUDE_MODEL, max_tokens=1800)

    # Kiểm tra cấu trúc trước khi trả về để frontend không bị vỡ
    opts = data.get("options")
    ans = str(data.get("correct_answer", "")).strip().upper()[:1]
    if not isinstance(opts, list) or len(opts) != 4 or ans not in "ABCD" or not data.get("prompt"):
        raise claude_client.ClaudeError("AI tạo câu hỏi chưa đúng định dạng, vui lòng bấm tạo lại.")
    letters = "ABCD"
    clean_opts = []
    for i, o in enumerate(opts):
        text = str(o).strip()
        if len(text) > 2 and text[0].upper() in letters and text[1] in ".)":
            text = text[2:].strip()
        clean_opts.append(f"{letters[i]}. {text}")
    notes = data.get("option_notes") if isinstance(data.get("option_notes"), dict) else {}
    return {
        "id": f"ai_{question.get('id', 'q')}",
        "type": "mcq",
        "skill": question.get("skill", ""),
        "passage": str(data.get("passage", "")),
        "prompt": str(data["prompt"]),
        "options": clean_opts,
        "correct_answer": ans,
        "explanation": str(data.get("explanation", "")),
        "option_notes": {k.upper()[:1]: str(v) for k, v in notes.items() if k and k.upper()[:1] in letters},
        "tip": question.get("tip", ""),
        "vocab": [],
        "ai_generated": True,
    }


async def vocab_deep_dive(word: str, exam: str, context: Optional[str], lang: str) -> Dict[str, Any]:
    exam = "IELTS" if exam.upper() == "IELTS" else "SAT"
    focus = (
        "Focus on how the word appears in SAT Words-in-Context questions: precise nuance, words it is often confused with, "
        "and how context clues reveal its meaning."
        if exam == "SAT"
        else "Focus on using the word naturally in IELTS Writing Task 2 and Speaking: collocations, register, and band-7+ example sentences."
    )
    system = (
        f"You are an expert {exam} vocabulary coach for Vietnamese learners. {focus} JSON keys: "
        "nuance (2-3 sentences on exact meaning and connotation), "
        "word_family (array of strings like 'resilience (n)'), "
        "collocations (array of 3-5 natural collocations), "
        "examples (array of 2 new example sentences in English, exam-style), "
        "confusables (array of objects {word, difference}) — 1-3 commonly confused words, "
        "memory_tip (one short mnemonic or memory trick, may use Vietnamese). "
        + _lang_line(lang)
    )
    payload = {"word": word[:60], "exam": exam, "context_sentence": (context or "")[:400]}
    return await claude_client.ask_claude_json(system, payload, model=config.CLAUDE_FAST_MODEL, max_tokens=900)


async def check_sentence(word: str, sentence: str, exam: str, lang: str) -> Dict[str, Any]:
    system = (
        "You are a friendly but honest English teacher. The student wrote ONE sentence using a target word. "
        "Judge whether the target word is used correctly (meaning, grammar, collocation, register) and whether the "
        "sentence is grammatical. JSON keys: "
        "uses_word_correctly (boolean), score (integer 0-10), "
        "feedback (2-3 sentences, specific), corrected (the student's sentence with minimal fixes; same as original if already correct), "
        "upgraded (a more natural, higher-level version suitable for the exam). "
        + _lang_line(lang)
    )
    payload = {"target_word": word[:60], "exam": exam, "student_sentence": sentence.strip()[:400]}
    return await claude_client.ask_claude_json(system, payload, model=config.CLAUDE_FAST_MODEL, max_tokens=700)
