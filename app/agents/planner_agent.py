import json
from typing import Any, Dict

from app.services.llm import LLMService, LLMServiceError


class PlannerAgentError(RuntimeError):
    pass


class PlannerAgent:
    """Planner Agent that generates a structured research plan for a topic.

    This agent uses the shared `LLMService` to request a plan from the configured
    LLM provider. It expects the LLM to return JSON with a title and subtasks
    but includes basic fallback handling.
    """

    def __init__(self, llm: LLMService | None = None) -> None:
        self.llm = llm or LLMService()

    def _build_prompt(self, topic: str) -> str:
        return (
            f"Create a concise, structured research plan for the topic: '{topic}'. "
            "Return a JSON object with 'title' and 'subtasks'. Each subtask must "
            "have a 'title' and 'description'. Include 4-6 subtasks covering: define the topic, "
            "identify key questions, gather sources, analyze information, and summarize findings."
        )

    def create_plan(self, topic: str) -> Dict[str, Any]:
        prompt = self._build_prompt(topic)

        try:
            # Planner tasks can be more elaborate; allow more time for the model
            text = self.llm.generate_response(prompt, timeout=180.0)
        except LLMServiceError as exc:
            raise PlannerAgentError(f"LLM failure: {exc}")

        # Try to parse JSON from the model output
        try:
            data = json.loads(text)
        except Exception:
            # If parsing fails, wrap the raw text into a single subtask
            return {
                "title": f"Research plan for {topic}",
                "subtasks": [{"title": "Plan (raw)", "description": text}],
            }

        # Basic validation
        if not isinstance(data, dict) or "subtasks" not in data:
            raise PlannerAgentError("Malformed plan returned from LLM")

        return data
