"""
Client dùng chung để gọi Claude Messages API (chấm bài, gia sư AI, từ vựng).
"""
import json
import re
from typing import Any, Dict, Optional

import httpx

import config


class ClaudeError(Exception):
    pass


async def ask_claude(
    system: str,
    user_content: str,
    model: Optional[str] = None,
    max_tokens: int = 1200,
    timeout: Optional[float] = None,
) -> str:
    """Gửi 1 lượt hỏi tới Claude, trả về toàn bộ text. Ném ClaudeError nếu lỗi."""
    if not config.CLAUDE_API_KEY:
        raise ClaudeError("Chưa cấu hình CLAUDE_API_KEY / CLAUDE_API_CODE trên Vercel.")
    headers = {
        "x-api-key": config.CLAUDE_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": model or config.CLAUDE_MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user_content}],
    }
    try:
        async with httpx.AsyncClient(timeout=timeout or config.CLAUDE_TIMEOUT_SECONDS) as client:
            resp = await client.post(config.CLAUDE_API_URL, headers=headers, json=body)
    except httpx.TimeoutException as exc:
        raise ClaudeError("Claude phản hồi quá lâu, vui lòng thử lại.") from exc
    except httpx.HTTPError as exc:
        raise ClaudeError(f"Không kết nối được Claude API: {exc}") from exc

    if resp.status_code != 200:
        # Ghi log để xem trong Vercel > Logs (không lộ ra cho học viên)
        print(f"[claude_client] HTTP {resp.status_code}: {resp.text[:500]}")
        raise ClaudeError(f"Claude API trả lỗi HTTP {resp.status_code}.")

    data = resp.json()
    return "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    ).strip()


def parse_json(text: str) -> Dict[str, Any]:
    """Tách JSON object từ câu trả lời (bỏ ```json fences nếu có)."""
    cleaned = re.sub(r"```(?:json)?", "", text or "").strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ClaudeError("AI không trả về JSON hợp lệ.")
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        raise ClaudeError("AI trả về JSON bị lỗi định dạng.") from exc


async def ask_claude_json(system: str, payload: Any, model: Optional[str] = None, max_tokens: int = 1500) -> Dict[str, Any]:
    content = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    text = await ask_claude(
        system + "\nReturn ONLY one valid JSON object. No markdown fences, no text before or after.",
        content,
        model=model,
        max_tokens=max_tokens,
    )
    return parse_json(text)
