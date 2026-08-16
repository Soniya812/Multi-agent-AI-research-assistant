from typing import Any, Dict

from app.services.llm import LLMService, LLMServiceError


class WriterAgentError(RuntimeError):
    pass


class WriterAgent:
    """Writer Agent that formats research content into a Markdown report."""

    def __init__(self, llm: LLMService | None = None) -> None:
        self.llm = llm or LLMService()

    def _build_prompt(self, data: Dict[str, Any]) -> str:
        return (
            f"Generate a Markdown research report using the following structured input:\n"
            f"Title: {data['title']}\n"
            f"Summary: {data['summary']}\n"
            f"Key Concepts: {', '.join(data['key_concepts'])}\n"
            f"Important Points: {', '.join(data['important_points'])}\n"
            f"Conclusion: {data['conclusion']}\n\n"
            "Format the output with sections: Title, Introduction, Key Concepts, Important Points, Conclusion, and References. "
            "If no references are available, include a placeholder like 'References: None available yet.'"
        )

    def write(self, data: Dict[str, Any]) -> str:
        try:
            markdown = self.llm.generate_response(self._build_prompt(data), timeout=90.0)
        except LLMServiceError as exc:
            raise WriterAgentError(f"LLM failure: {exc}")

        return markdown.strip()
