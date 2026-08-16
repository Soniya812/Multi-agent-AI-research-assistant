from typing import Any, TypedDict

from app.agents.planner_agent import PlannerAgent
from app.agents.research_agent import ResearchAgent
from app.agents.writer_agent import WriterAgent


class WorkflowAgentError(RuntimeError):
    pass


class WorkflowState(TypedDict, total=False):
    topic: str
    plan: dict[str, Any]
    research: dict[str, Any]
    markdown: str


class WorkflowAgent:
    """LangGraph workflow that chains Planner -> Research -> Writer."""

    def __init__(self) -> None:
        self.planner = PlannerAgent()
        self.research = ResearchAgent()
        self.writer = WriterAgent()

    def _build_graph(self):
        try:
            from langgraph.graph import START, StateGraph
        except ImportError as exc:
            raise WorkflowAgentError(
                "LangGraph is not installed or not available in the environment. "
                "Install langgraph and retry."
            ) from exc

        graph = StateGraph(state_schema=WorkflowState, input_schema=WorkflowState, output_schema=WorkflowState)

        def plan_node(state: WorkflowState) -> dict[str, Any]:
            return {"plan": self.planner.create_plan(state["topic"])}

        def research_node(state: WorkflowState) -> dict[str, Any]:
            topic = state.get("topic")
            if not topic:
                raise WorkflowAgentError("Workflow state missing topic for research node")
            return {"research": self.research.research(topic)}

        def write_node(state: WorkflowState) -> dict[str, str]:
            research_data = state.get("research")
            if not research_data:
                raise WorkflowAgentError("Workflow state missing research output for writer node")
            return {"markdown": self.writer.write(research_data)}

        graph.add_node("plan", plan_node)
        graph.add_node("research", research_node)
        graph.add_node("write", write_node)
        graph.set_entry_point("plan")
        graph.add_edge("plan", "research")
        graph.add_edge("research", "write")
        graph.set_finish_point("write")

        return graph.compile()

    def run(self, topic: str) -> dict[str, Any]:
        graph = self._build_graph()
        try:
            result = graph.invoke({"topic": topic})
        except Exception as exc:
            raise WorkflowAgentError(f"LangGraph workflow execution failed: {exc}") from exc

        if result is None or not isinstance(result, dict):
            raise WorkflowAgentError("Unexpected workflow result")

        return {
            "plan": result.get("plan", {}),
            "research": result.get("research", {}),
            "markdown": result.get("markdown", ""),
        }
