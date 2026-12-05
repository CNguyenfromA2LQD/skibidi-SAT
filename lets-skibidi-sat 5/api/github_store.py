"""
Lưu nội dung vĩnh viễn bằng cách commit file JSON vào repo GitHub.

Vì sao: database của web nằm ở /tmp trên Vercel và bị xoá mỗi lần server khởi động lại.
Commit vào repo thì nội dung được giữ mãi; Vercel tự deploy lại (~1 phút) sau mỗi commit.

Các file được quản lý (đều nằm trong <GITHUB_APP_DIR>/api/):
  practice_articles.json : bài đọc AI đã bấm "Lưu"
  custom_vocab.json      : từ vựng admin đã duyệt
  custom_exams.json      : đề admin tạo / sửa / xoá

Biến môi trường trên Vercel:
  GITHUB_TOKEN   : fine-grained token, chỉ cấp "Contents: Read and write" cho repo này
  GITHUB_REPO    : "owner/repo", VD "CNguyenfromA2LQD/skibidi-SAT"
  GITHUB_APP_DIR : thư mục dự án trong repo (mặc định "lets-skibidi-sat 5")
  GITHUB_BRANCH  : mặc định "main"
"""
import base64
import json
import os
from typing import Any, Callable, Dict, List
from urllib.parse import quote

import httpx

TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
REPO = os.getenv("GITHUB_REPO", "").strip()
BRANCH = os.getenv("GITHUB_BRANCH", "main").strip() or "main"
APP_DIR = os.getenv("GITHUB_APP_DIR", "lets-skibidi-sat 5").strip().strip("/")

ARTICLES_FILE = "practice_articles.json"
VOCAB_FILE = "custom_vocab.json"
EXAMS_FILE = "custom_exams.json"


class GitHubStoreError(Exception):
    pass


def enabled() -> bool:
    return bool(TOKEN and REPO)


def repo_path(filename: str) -> str:
    # Giữ tương thích với biến cũ GITHUB_ARTICLES_PATH (bản trước)
    if filename == ARTICLES_FILE and os.getenv("GITHUB_ARTICLES_PATH"):
        return os.getenv("GITHUB_ARTICLES_PATH", "").strip()
    return f"{APP_DIR}/api/{filename}" if APP_DIR else f"api/{filename}"


def _url(filename: str) -> str:
    return f"https://api.github.com/repos/{REPO}/contents/{quote(repo_path(filename))}"


def _headers() -> Dict[str, str]:
    return {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "skibidi-sat"}


async def update_json(filename: str, change: Callable[[Any], Any], message: str, empty: Any = None) -> None:
    """Đọc file JSON trên GitHub, áp dụng `change(data) -> data mới`, rồi commit. Thử lại 1 lần khi xung đột (409)."""
    if not enabled():
        raise GitHubStoreError("Chưa cấu hình GITHUB_TOKEN / GITHUB_REPO.")
    empty = [] if empty is None else empty
    async with httpx.AsyncClient(timeout=20) as client:
        for attempt in range(2):
            r = await client.get(_url(filename), headers=_headers(), params={"ref": BRANCH})
            if r.status_code == 404:
                sha, current = None, json.loads(json.dumps(empty))
            elif r.status_code == 200:
                data = r.json()
                sha = data.get("sha")
                try:
                    raw = base64.b64decode(data.get("content", "")).decode("utf-8").strip()
                    current = json.loads(raw) if raw else json.loads(json.dumps(empty))
                except (ValueError, UnicodeDecodeError):
                    raise GitHubStoreError(f"File {filename} trên GitHub không phải JSON hợp lệ.")
                if type(current) is not type(empty):
                    current = json.loads(json.dumps(empty))
            else:
                raise GitHubStoreError(f"Không đọc được {filename} trên GitHub (HTTP {r.status_code}). Kiểm tra GITHUB_TOKEN / GITHUB_REPO / GITHUB_APP_DIR.")

            new = change(current)
            body = {"message": message, "branch": BRANCH,
                    "content": base64.b64encode((json.dumps(new, ensure_ascii=False, indent=1) + "\n").encode("utf-8")).decode("ascii")}
            if sha:
                body["sha"] = sha
            w = await client.put(_url(filename), headers=_headers(), json=body)
            if w.status_code in (200, 201):
                return
            if w.status_code == 409 and attempt == 0:
                continue
            print(f"[github_store] HTTP {w.status_code}: {w.text[:300]}")
            raise GitHubStoreError(f"Không commit được {filename} lên GitHub (HTTP {w.status_code}).")


# ---------------------------------------------------------------- bài đọc (giữ API cũ)
async def add_article(article: Dict[str, Any]) -> None:
    def change(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [a for a in items if a.get("id") != article["id"]] + [article]
    await update_json(ARTICLES_FILE, change, f"Lưu bài đọc: {article.get('title', article['id'])[:60]}")


async def remove_article(article_id: str) -> None:
    await update_json(ARTICLES_FILE, lambda items: [a for a in items if a.get("id") != article_id], f"Bỏ lưu bài đọc {article_id}")
