from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from ..graph.state import AgentState
from ..tools.registry import ToolRegistry
from ..config import settings
from ..observability.otel import tracer

registry = ToolRegistry()
llm = ChatGroq(model=settings.GROQ_MODEL_PLANNER, temperature=0.1, api_key=settings.GROQ_API_KEY)

async def run(state: AgentState) -> dict:
    findings = list(state.get("research_findings", []))

    for subtask in state.get("plan", []):
        # Each subtask triggers a tool invocation
        result = await registry.dispatch(
            tool_name="web_search",
            query=subtask.get("task", ""),
            task_id=state.get("task_id", "")
        )
        findings.append({
            "subtask_id": subtask.get("id"),
            "subtask": subtask.get("task"),
            "result": result,
        })

    return {
        "research_findings": findings,
        "iteration_count": state.get("iteration_count", 0) + 1,
    }
