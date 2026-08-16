import json
import re
from typing import Any, Dict, Optional

from app.services.llm import LLMService, LLMServiceError


class ResearchAgentError(RuntimeError):
    pass


class ResearchAgent:
    """Research Agent that produces a detailed research summary for a topic.

    Uses the shared LLMService so it can be orchestrated alongside other
    agents (Planner, Writer, etc.). Returns structured JSON when possible,
    otherwise falls back to a raw-text summary wrapped into the response.
    """

    def __init__(self, llm: LLMService | None = None) -> None:
        self.llm = llm or LLMService()

    def _build_prompt(self, topic: str) -> str:
        return (
            f"Provide a detailed research summary for the topic '{topic}'. "
            "Return a JSON object with the following fields: 'title', 'summary', "
            "'key_concepts' (array of short strings), 'important_points' (array), "
            "and 'conclusion'. Give clear, concise items suitable for further processing."
        )

    def research(self, topic: str) -> Dict[str, Any]:
        prompt = self._build_prompt(topic)
        try:
            print("Starting LLM call...")
            text = self.llm.generate_response(prompt, timeout=120.0)
            print("LLM call completed!")
        except LLMServiceError as exc:
            raise ResearchAgentError(f"LLM failure: {exc}")

        def _extract_json_from_text(s: str) -> Optional[Dict[str, Any]]:
            # 1) Look for fenced code blocks with optional "json" marker
            fence_re = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.IGNORECASE | re.DOTALL)
            for m in fence_re.finditer(s):
                candidate = m.group(1).strip()
                try:
                    return json.loads(candidate)
                except Exception:
                    continue

            # 2) Fallback: find the first balanced {...} JSON object in the text
            start = s.find("{")
            if start == -1:
                return None
            depth = 0
            for i in range(start, len(s)):
                if s[i] == "{":
                    depth += 1
                elif s[i] == "}":
                    depth -= 1
                    if depth == 0:
                        candidate = s[start : i + 1]
                        try:
                            return json.loads(candidate)
                        except Exception:
                            return None
            return None

        # Attempt to extract JSON from possible markdown/code-fenced LLM output
        data = _extract_json_from_text(text)
        if data is None:
            try:
                data = json.loads(text)
            except Exception:
                # wrap raw text into the structured shape
                return {
                    "title": f"Research summary for {topic}",
                    "summary": text,
                    "key_concepts": [],
                    "important_points": [],
                    "conclusion": "",
                }

        # Basic validation
        if not isinstance(data, dict):
            raise ResearchAgentError("Malformed research output from LLM")

        # Ensure keys exist; provide defaults if necessary
        return {
            "title": data.get("title", f"Research summary for {topic}"),
            "summary": data.get("summary", ""),
            "key_concepts": data.get("key_concepts", []),
            "important_points": data.get("important_points", []),
            "conclusion": data.get("conclusion", ""),
        }
