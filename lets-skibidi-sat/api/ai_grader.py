"""
Chấm bài tốc độ cao bằng Python + Claude Messages API cho let's skibidi SAT.
"""
import json
import re
from typing import Any, Dict, List, Optional, Tuple

import httpx

import config


def _score_mcq_fast(
    questions: List[Dict[str, Any]],
    answers: Dict[str, str],
) -> Tuple[int, int, List[Dict[str, Any]], List[Dict[str, Any]]]:
    correct_items: List[Dict[str, Any]] = []
    wrong_items: List[Dict[str, Any]] = []
    mcq_total = 0

    for idx, q in enumerate(questions, start=1):
        if q.get("type") == "essay":
            continue
        mcq_total += 1
        qid = q["id"]
        user_ans = (answers.get(qid) or "").strip().upper()[:1]
        expected = (q.get("correct_answer") or "").strip().upper()[:1]
        item = {
            "question_number": idx,
            "question_id": qid,
            "skill": q.get("skill", "General"),
            "prompt": q.get("prompt", ""),
            "user_answer": user_ans or "(Bỏ trống / Blank)",
            "correct_answer": expected,
            "explanation": q.get("explanation", ""),
        }
        if user_ans == expected and expected != "":
            correct_items.append(item)
        else:
            wrong_items.append(item)

    return len(correct_items), mcq_total, correct_items, wrong_items


def _estimate_essay_local(essay_text: str) -> Dict[str, Any]:
    words = re.findall(r"\b[a-zA-Z0-9'-]+\b", essay_text or "")
    wc = len(words)
    paragraphs = [p.strip() for p in (essay_text or "").split("\n") if p.strip()]
    unique_ratio = len(set(w.lower() for w in words)) / max(wc, 1)

    if wc < 30:
        band = 3.5
    elif wc < 80:
        band = 5.0
    elif wc < 150:
        band = 6.0
    elif wc < 220:
        band = 6.5 if unique_ratio < 0.45 else 7.0
    else:
        band = 7.5 if (len(paragraphs) >= 3 and unique_ratio >= 0.42) else 7.0

    strengths, weaknesses = [], []
    if wc >= 150:
        strengths.append(f"Độ dài bài viết tốt ({wc} từ), đủ triển khai lập luận.")
    else:
        weaknesses.append(f"Bài viết còn ngắn ({wc} từ). Nên viết tối thiểu 250 từ cho IELTS Writing Task 2.")
    if len(paragraphs) >= 3:
        strengths.append(f"Bố cục rõ ràng gồm {len(paragraphs)} đoạn văn.")
    else:
        weaknesses.append("Nên tách rõ mở bài, 2 đoạn thân bài và kết bài.")

    return {
        "word_count": wc,
        "band": band,
        "criteria": {
            "Task Response": band,
            "Coherence & Cohesion": min(9.0, band + (0.5 if len(paragraphs) >= 3 else -0.5)),
            "Lexical Resource": min(9.0, band + (0.5 if unique_ratio >= 0.48 else 0.0)),
            "Grammatical Range & Accuracy": band,
        },
        "strengths": strengths,
        "weaknesses": weaknesses,
    }


def _compute_scaled_score(
    exam_type: str,
    correct_count: int,
    mcq_total: int,
    essay_band: Optional[float] = None,
) -> Tuple[str, float, float]:
    ratio = (correct_count / mcq_total) if mcq_total > 0 else 0.0
    if exam_type.upper() == "SAT":
        scaled = int(round((400 + ratio * 1200) / 10) * 10)
        return f"{scaled} / 1600", float(scaled), 1600.0
    mcq_band = round((3.0 + ratio * 6.0) * 2) / 2
    final_band = round(((mcq_band + essay_band) / 2) * 2) / 2 if essay_band is not None else mcq_band
    return f"Band {final_band:.1f} / 9.0", float(final_band), 9.0


async def _call_claude_grader(
    exam: Dict[str, Any],
    correct_items: List[Dict[str, Any]],
    wrong_items: List[Dict[str, Any]],
    essays: List[Dict[str, Any]],
    language: str,
) -> Optional[Dict[str, Any]]:
    if not config.CLAUDE_API_KEY:
        return None

    lang_instruction = (
        "Viết toàn bộ nhận xét, phân tích bằng tiếng Việt rõ ràng, chuyên sâu."
        if language == "vi"
        else "Write all feedback and analysis in clear, academic English."
    )

    system_prompt = (
        "You are an expert SAT & IELTS examiner. Return ONLY valid JSON with keys: "
        "summary (string), strengths (list of strings), mistake_analysis (list of objects with "
        "question_id, root_cause, improvement_tip), essay_evaluation (object or null with band, "
        "criteria object, strengths list, weaknesses list), study_plan (list of 3 actionable steps). "
        + lang_instruction
    )

    headers = {
        "x-api-key": config.CLAUDE_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": config.CLAUDE_MODEL,
        "max_tokens": 1600,
        "system": system_prompt,
        "messages": [
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "exam_title": exam["title"],
                        "exam_type": exam["exam_type"],
                        "correct_answers": correct_items,
                        "wrong_answers": wrong_items,
                        "essays": essays,
                    },
                    ensure_ascii=False,
                ),
            }
        ],
    }

    try:
        async with httpx.AsyncClient(timeout=config.CLAUDE_TIMEOUT_SECONDS) as client:
            resp = await client.post(config.CLAUDE_API_URL, headers=headers, json=body)
            resp.raise_for_status()
            data = resp.json()
            text = "".join(
                block.get("text", "")
                for block in data.get("content", [])
                if block.get("type") == "text"
            )
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                return json.loads(match.group(0))
    except Exception:
        return None
    return None


async def grade_submission(
    exam: Dict[str, Any],
    answers: Dict[str, str],
    language: str = "vi",
) -> Dict[str, Any]:
    questions = exam["questions"]
    correct_cnt, mcq_total, correct_items, wrong_items = _score_mcq_fast(questions, answers)

    essays = []
    local_essay_eval = None
    for idx, q in enumerate(questions, start=1):
        if q.get("type") == "essay":
            ans_text = (answers.get(q["id"]) or "").strip()
            essays.append({"question_number": idx, "question_id": q["id"], "prompt": q["prompt"], "response": ans_text})
            local_essay_eval = _estimate_essay_local(ans_text)

    claude_result = await _call_claude_grader(exam, correct_items, wrong_items, essays, language)
    grading_engine = "claude-api" if claude_result else "local-fast-engine"

    essay_band = None
    if claude_result and isinstance(claude_result.get("essay_evaluation"), dict):
        essay_band = float(claude_result["essay_evaluation"].get("band", 6.0))
    elif local_essay_eval:
        essay_band = float(local_essay_eval["band"])

    score_display, score_numeric, max_score = _compute_scaled_score(
        exam["exam_type"], correct_cnt, mcq_total, essay_band
    )

    if claude_result:
        report = {
            "summary": claude_result.get("summary", ""),
            "strengths": claude_result.get("strengths", []),
            "correct_items": correct_items,
            "wrong_items": wrong_items,
            "mistake_analysis": claude_result.get("mistake_analysis", []),
            "essay_evaluation": claude_result.get("essay_evaluation", local_essay_eval),
            "study_plan": claude_result.get("study_plan", []),
        }
    else:
        strength_skills = sorted(list({item["skill"] for item in correct_items}))
        weak_skills = sorted(list({item["skill"] for item in wrong_items}))
        if language == "vi":
            summary = (
                f"Bạn trả lời đúng {correct_cnt}/{mcq_total} câu trắc nghiệm. "
                + (f"Điểm bài viết ước tính: Band {essay_band:.1f}. " if essay_band is not None else "")
                + "Gắn biến CLAUDE_API_KEY trên Vercel hoặc api/config.py để bật chấm chuyên sâu bằng Claude AI."
            )
            strengths = (
                [f"Làm tốt nhóm kỹ năng: {', '.join(strength_skills)}."] if strength_skills else ["Đã hoàn thành bài thi đúng thời gian."]
            )
            study_plan = [
                f"Ôn tập lại các dạng câu sai: {', '.join(weak_skills)}." if weak_skills else "Tăng độ khó đề thi để duy trì phong độ.",
                "Ghi chú nguyên nhân sai cho từng câu trong bảng phân tích bên dưới.",
                "Làm lại đề tương tự sau 48 giờ để kiểm tra mức độ tiến bộ.",
            ]
        else:
            summary = (
                f"You answered {correct_cnt}/{mcq_total} objective questions correctly. "
                + (f"Estimated essay score: Band {essay_band:.1f}. " if essay_band is not None else "")
                + "Set CLAUDE_API_KEY in Vercel Environment Variables or api/config.py for live Claude AI grading."
            )
            strengths = (
                [f"Strong performance in: {', '.join(strength_skills)}."] if strength_skills else ["Completed the exam within the time limit."]
            )
            study_plan = [
                f"Review missed skill areas: {', '.join(weak_skills)}." if weak_skills else "Maintain momentum with harder timed sections.",
                "Log the root cause of each incorrect answer from the error breakdown below.",
                "Retake a similar timed mock test in 48 hours to measure progress.",
            ]

        report = {
            "summary": summary,
            "strengths": strengths,
            "correct_items": correct_items,
            "wrong_items": wrong_items,
            "mistake_analysis": [
                {
                    "question_id": w["question_id"],
                    "root_cause": w["explanation"],
                    "improvement_tip": f"Xem lại phần {w['skill']}." if language == "vi" else f"Review {w['skill']}.",
                }
                for w in wrong_items
            ],
            "essay_evaluation": local_essay_eval,
            "study_plan": study_plan,
        }

    return {
        "score_display": score_display,
        "score_numeric": score_numeric,
        "max_score": max_score,
        "correct_count": correct_cnt,
        "total_questions": len(questions),
        "grading_engine": grading_engine,
        "report": report,
    }
