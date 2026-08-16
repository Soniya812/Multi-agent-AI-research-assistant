from typing import Any, TypedDict


class WorkflowState(TypedDict, total=False):
    """Typed state carried through the sequential research workflow."""

    topic: str
    plan: dict[str, Any]
    research: dict[str, Any]
    markdown: str
    review: dict[str, Any]