from typing import Any

from app.agents.planner_agent import PlannerAgent
from app.agents.research_agent import ResearchAgent
from app.agents.writer_agent import WriterAgent
from app.workflow.state import WorkflowState

planner_agent = PlannerAgent()
research_agent = ResearchAgent()
writer_agent = WriterAgent()


def planner_node(state: WorkflowState) -> dict[str, Any]:
    """Run the planner agent and store its structured plan in state."""

    plan = planner_agent.create_plan(state["topic"])
    return {**state, "plan": plan}


def research_node(state: WorkflowState) -> dict[str, Any]:
    """Run the research agent and store its structured summary in state."""

    research = research_agent.research(state["topic"])
    return {**state, "research": research}


def writer_node(state: WorkflowState) -> dict[str, Any]:
    """Run the writer agent and store the generated Markdown report in state."""

    markdown = writer_agent.write(state["research"])
    return {**state, "markdown": markdown}
