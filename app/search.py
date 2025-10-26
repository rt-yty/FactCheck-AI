import asyncio
from typing import List, Tuple

from ddgs import DDGS

from .config import HTTP_TIMEOUT
from .net import dedup_by_domain, fetch, client
from .text_utils import snippet

async def search_and_scrape(query: str, max_sources: int) -> List[Tuple[str, str, str]]:
    with DDGS() as ddgs:
        iterator = ddgs.text(query, max_results=max_sources * 5,
                             region="wt-wt", safesearch="moderate")
        hits = list(iterator)

    hits = dedup_by_domain(hits, max_sources * 3)
    urls  = [h.get("href") or h.get("url") for h in hits if h.get("href") or h.get("url")]
    titles = [h.get("title") or "" for h in hits]

    results: List[Tuple[str, str, str]] = []
    async with client(HTTP_TIMEOUT) as c:
        pages = await asyncio.gather(*[asyncio.create_task(fetch(c, u)) for u in urls])

    for t, u, (ptitle, body) in zip(titles, urls, pages):
        title = t or ptitle or ""
        snippet_source = body or title
        results.append((title, u, snippet(snippet_source, query)))
    return results[:max_sources]