from typing import Any

from langgraph.graph import END, START, StateGraph

from app.workflow.nodes import planner_node, research_node, writer_node
from app.workflow.state import WorkflowState


def compile_workflow() -> Any:
    """Build and compile the sequential LangGraph workflow."""

    workflow = StateGraph(state_schema=WorkflowState)
    workflow.add_node("planner", planner_node)
    workflow.add_node("research", research_node)
    workflow.add_node("writer", writer_node)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "research")
    workflow.add_edge("research", "writer")
    workflow.add_edge("writer", END)

    return workflow.compile()
