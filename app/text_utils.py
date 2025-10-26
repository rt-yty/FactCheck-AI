import json
import re
from bs4 import BeautifulSoup

def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for s in soup(["script", "style", "noscript"]):
        s.decompose()
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def snippet(text: str, query: str, size: int = 400) -> str:
    if not text:
        return ""
    q = query.strip().lower()
    idx = text.lower().find(q[:80]) if q else -1
    if idx == -1:
        return text[:size]
    start = max(0, idx - size // 2)
    end = min(len(text), start + size)
    return text[start:end]

def pack_evidence(elems: list[tuple[str, str, str]]) -> str:
    blocks = []
    for title, url, snip in elems:
        safe_title = title or url
        blocks.append(f"[TITLE] {safe_title}\n[URL] {url}\n[SNIPPET] {snip}")
    return "\n\n---\n\n".join(blocks)

def parse_json(s: str) -> dict:
    try:
        return json.loads(s)
    except Exception:
        m = re.search(r"\{.*\}", s, flags=re.S)
        if m:
            return json.loads(m.group(0))
    raise ValueError("Model returned non-JSON")