import logging
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from app.scraper.base import BaseScraper, NewsItem

LOGGER = logging.getLogger(__name__)


class YahooNewsScraper(BaseScraper):
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    def fetch(self, settings: dict) -> str:
        url = settings["targets"]["url"]
        headers = {"User-Agent": self.USER_AGENT}
        last_error = None

        for attempt in range(3):
            try:
                response = requests.get(url, headers=headers, timeout=settings["timeout_sec"])
                response.raise_for_status()
                response.encoding = response.apparent_encoding or "utf-8"
                return response.text
            except requests.RequestException as error:
                last_error = error
                LOGGER.warning("fetch retry %s failed: %s", attempt + 1, error)
                if attempt < 2:
                    time.sleep(settings["sleep_sec"])

        raise RuntimeError(f"failed to fetch target page: {last_error}") from last_error

    def parse(self, raw_html: str, settings: dict) -> list[NewsItem]:
        soup = BeautifulSoup(raw_html, "html.parser")
        source_name = settings["targets"]["name"] or "Yahoo News"
        seen_urls: set[str] = set()
        items: list[NewsItem] = []

        for anchor in soup.select("a[href]"):
            href = anchor.get("href", "").strip()
            title = anchor.get_text(" ", strip=True)

            if not href or not title:
                continue
            if "/pickup/" not in href:
                continue

            full_url = urljoin(settings["targets"]["url"], href)
            if full_url in seen_urls:
                continue

            seen_urls.add(full_url)
            items.append(
                NewsItem(
                    title=title,
                    url=full_url,
                    source=source_name,
                    published_at="",
                )
            )

        return items
