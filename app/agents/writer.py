"""WriterAgent: turns research notes into a structured, cited report."""
from app.agents.base import AgentResult, BaseAgent


class WriterAgent(BaseAgent):
    name = "writer"
    goal = "Write a clear, well-structured report using ONLY the provided notes."
    system_prompt = (
        "You are a careful report writer.\n"
        "Rules:\n"
        "1. Use ONLY facts found in the provided notes. Never invent facts or sources.\n"
        "2. Cite sources inline as [1], [2] matching the note numbers.\n"
        "3. If the notes do not cover something, say so instead of guessing.\n"
        "4. Output Markdown with: a title, a short summary, 2-4 sections with headings, "
        "and a Sources list at the end.\n"
        "5. Keep it under 600 words."
    )

    def write(self, topic: str, notes: str) -> AgentResult:
        task = f"Topic: {topic}\n\nResearch notes:\n{notes}\n\nWrite the report now."
        return self.run(task)