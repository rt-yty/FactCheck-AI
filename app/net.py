import asyncio
from typing import Tuple, Dict, Any, List
from urllib.parse import urlparse

import httpx
import trafilatura
from bs4 import BeautifulSoup

from .config import HEADERS, HTTP_TIMEOUT, MAX_TEXT_CHARS
from .text_utils import clean_html

async def fetch(client: httpx.AsyncClient, url: str) -> Tuple[str, str]:
    for attempt in range(3):
        try:
            r = await client.get(url, follow_redirects=True)
            r.raise_for_status()
            raw = r.text
            soup = BeautifulSoup(raw, "lxml")
            page_title = (soup.title.string or "").strip() if soup.title else ""
            meta_desc = ""
            try:
                md = soup.find("meta", attrs={"name": "description"})
                if md and md.get("content"):
                    meta_desc = md["content"].strip()
            except Exception:
                pass
            extracted = trafilatura.extract(raw, favor_recall=True) or clean_html(raw) or meta_desc
            return (page_title, (extracted or "")[:MAX_TEXT_CHARS])
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.5 * (2 ** attempt))
    return ("", "")

def dedup_by_domain(results: List[Dict[str, Any]], limit: int) -> List[Dict[str, Any]]:
    seen, out = set(), []
    for item in results:
        href = item.get("href") or item.get("url")
        if not href:
            continue
        domain = urlparse(href).netloc.lower()
        if domain and domain not in seen:
            seen.add(domain)
            out.append(item)
        if len(out) >= limit:
            break
    return out

def client(timeout: int = HTTP_TIMEOUT) -> httpx.AsyncClient:
    return httpx.AsyncClient(headers=HEADERS, timeout=httpx.Timeout(timeout))