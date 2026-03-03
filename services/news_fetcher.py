"""
news_fetcher.py
---------------
Fetches the latest AI-related news headline using NewsAPI (primary)
with a feedparser RSS fallback.
"""

import logging
from dataclasses import dataclass

import aiohttp
import feedparser

logger = logging.getLogger(__name__)


@dataclass
class NewsArticle:
    title: str
    description: str
    url: str
    source: str


class NewsFetcher:
    # Google News RSS for AI topics — free, no key required
    RSS_FEED_URL = (
        "https://news.google.com/rss/search?"
        "q=artificial+intelligence&hl=en-US&gl=US&ceid=US:en"
    )
    NEWSAPI_ENDPOINT = "https://newsapi.org/v2/everything"

    def __init__(self, newsapi_key: str | None = None):
        self.newsapi_key = newsapi_key

    async def fetch(self) -> NewsArticle:
        """
        Try NewsAPI first; fall back to Google News RSS if unavailable.
        Raises RuntimeError if both sources fail.
        """
        if self.newsapi_key:
            try:
                article = await self._fetch_from_newsapi()
                logger.info("News fetched from NewsAPI: %s", article.title)
                return article
            except Exception as exc:
                logger.warning("NewsAPI failed (%s); falling back to RSS.", exc)

        article = await self._fetch_from_rss()
        logger.info("News fetched from RSS: %s", article.title)
        return article

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    async def _fetch_from_newsapi(self) -> NewsArticle:
        params = {
            "q": "artificial intelligence",
            "sortBy": "publishedAt",
            "pageSize": 1,
            "language": "en",
            "apiKey": self.newsapi_key,
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(
                self.NEWSAPI_ENDPOINT, params=params, timeout=aiohttp.ClientTimeout(total=15)
            ) as resp:
                resp.raise_for_status()
                data = await resp.json()

        articles = data.get("articles", [])
        if not articles:
            raise ValueError("NewsAPI returned zero articles.")

        art = articles[0]
        return NewsArticle(
            title=art.get("title") or "No title",
            description=art.get("description") or art.get("content") or "",
            url=art.get("url") or "",
            source=art.get("source", {}).get("name") or "NewsAPI",
        )

    async def _fetch_from_rss(self) -> NewsArticle:
        # feedparser is synchronous — run in thread pool to avoid blocking the loop
        import asyncio

        loop = asyncio.get_event_loop()
        feed = await loop.run_in_executor(None, feedparser.parse, self.RSS_FEED_URL)

        entries = feed.get("entries", [])
        if not entries:
            raise RuntimeError("RSS feed returned zero entries.")

        entry = entries[0]
        return NewsArticle(
            title=entry.get("title") or "No title",
            description=entry.get("summary") or "",
            url=entry.get("link") or "",
            source="Google News RSS",
        )
