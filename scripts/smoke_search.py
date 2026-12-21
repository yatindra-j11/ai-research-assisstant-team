"""Manual check that web search works. Run: python -m scripts.smoke_search "your query" """
import sys

from app.tools import build_default_registry

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "UPI rural India adoption"
    result = build_default_registry().call("web_search", {"query": query})
    print(result.text)
    for src in result.sources:
        print(f"- {src.title}\n  {src.url}\n  {src.content[:120]}")