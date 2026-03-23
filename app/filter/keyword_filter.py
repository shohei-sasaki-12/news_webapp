from app.scraper.base import NewsItem


def apply_keyword_filter(items: list[NewsItem], settings: dict) -> list[NewsItem]:
    include_keywords = [keyword.lower() for keyword in settings.get("include_keywords", [])]
    exclude_keywords = [keyword.lower() for keyword in settings.get("exclude_keywords", [])]

    filtered_items: list[NewsItem] = []
    for item in items:
        normalized_title = item.title.lower()

        excluded = any(keyword in normalized_title for keyword in exclude_keywords)
        if excluded:
            item.matched = False
            filtered_items.append(item)
            continue

        if not include_keywords:
            item.matched = True
        else:
            item.matched = any(keyword in normalized_title for keyword in include_keywords)

        filtered_items.append(item)

    return filtered_items
