"""Web search tool backed by DuckDuckGo (free, no API key)."""
from app.tools.base import Source, Tool, ToolResult


def _ddgs_search(query: str, max_results: int) -> list[dict]:
    # Imported lazily so tests and offline runs do not need the package.
    try:
        from ddgs import DDGS
    except ImportError:  # older installs used the previous package name
        from duckduckgo_search import DDGS
    return list(DDGS().text(query, max_results=max_results))


def make_web_search_tool(search_fn=None, max_results: int = 5) -> Tool:
    """search_fn(query, max_results) -> list of {title, href, body}. Injectable for tests."""
    search = search_fn or _ddgs_search

    def web_search(query: str) -> ToolResult:
        query = (query or "").strip()
        if not query:
            return ToolResult("Search query is empty.", is_error=True)
        try:
            rows = search(query, max_results)
        except Exception as exc:
            return ToolResult(f"Search failed: {exc}", is_error=True)

        sources = []
        for row in rows or []:
            url = (row.get("href") or row.get("url") or "").strip()
            if not url:
                continue
            sources.append(
                Source(
                    title=(row.get("title") or url).strip(),
                    url=url,
                    content=(row.get("body") or "").strip(),
                )
            )
        if not sources:
            return ToolResult("No results found. Try different search words.")
        return ToolResult(f"{len(sources)} results", sources=sources)

    return Tool(
        name="web_search",
        description="Search the web. Returns titles, URLs and short snippets.",
        parameters={"query": "search words"},
        func=web_search,
    )