"""Tool registry: the functions agents are allowed to call.

A tool never raises into the agent loop. Every failure becomes a ToolResult with
is_error=True, so the agent can read the error and decide what to do next.
"""
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Source:
    """One piece of evidence: a web page or search hit."""
    title: str
    url: str
    content: str = ""


@dataclass
class ToolResult:
    text: str = ""
    sources: list[Source] = field(default_factory=list)
    is_error: bool = False


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, str]  # argument name -> short description
    func: Callable[..., ToolResult]


class ToolRegistry:
    def __init__(self, tools: list[Tool] | None = None):
        self._tools: dict[str, Tool] = {}
        for tool in tools or []:
            self.register(tool)

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")
        self._tools[tool.name] = tool

    def names(self) -> list[str]:
        return list(self._tools)

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def subset(self, names) -> "ToolRegistry":
        """New registry with only the allowed tools (per-agent allowlist).

        Names that are not registered are ignored, so an optional tool
        (for example an MCP tool) can be allowlisted even when it is absent.
        """
        return ToolRegistry([self._tools[n] for n in names if n in self._tools])

    def describe(self) -> str:
        """Text for the agent's system prompt."""
        if not self._tools:
            return "(no tools available)"
        lines = []
        for tool in self._tools.values():
            args = ", ".join(tool.parameters) or ""
            lines.append(f"- {tool.name}({args}): {tool.description}")
            for arg, desc in tool.parameters.items():
                lines.append(f"    {arg}: {desc}")
        return "\n".join(lines)

    def call(self, name: str, args: dict | None = None) -> ToolResult:
        tool = self._tools.get(name)
        if tool is None:
            known = ", ".join(self._tools) or "none"
            return ToolResult(f"Unknown tool '{name}'. Available tools: {known}", is_error=True)
        try:
            return tool.func(**(args or {}))
        except TypeError as exc:
            return ToolResult(f"Bad arguments for '{name}': {exc}", is_error=True)
        except Exception as exc:  # a broken tool must not crash the agent loop
            return ToolResult(f"Tool '{name}' failed: {exc}", is_error=True)