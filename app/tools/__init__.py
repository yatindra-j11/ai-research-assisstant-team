from app.tools.base import ToolRegistry
from app.tools.search import make_web_search_tool


def build_default_registry() -> ToolRegistry:
    """Every tool that needs no external server."""
    return ToolRegistry([make_web_search_tool()])