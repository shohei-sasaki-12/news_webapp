from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(slots=True)
class NewsItem:
    title: str
    url: str
    source: str
    published_at: str
    matched: bool = False


class BaseScraper(ABC):
    @abstractmethod
    def fetch(self, settings: dict) -> str:
        raise NotImplementedError

    @abstractmethod
    def parse(self, raw_html: str, settings: dict) -> list[NewsItem]:
        raise NotImplementedError
