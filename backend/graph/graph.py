from langgraph.graph import StateGraph, END
from .state import AgentState
from ..agents import planner, researcher, tool_router, critic, reporter
from .edges import should_continue_research, should_retry_critique

def build_graph(checkpointer=None):
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("planner",      planner.run)
    graph.add_node("researcher",   researcher.run)
    graph.add_node("tool_router",  tool_router.run)
    graph.add_node("critic",       critic.run)
    graph.add_node("reporter",     reporter.run)

    # Flow: planner → researcher → tool_router (loop) → critic → branch
    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "tool_router")

    # Tool router can loop back to researcher (fetch more data if needed)
    graph.add_conditional_edges(
        "tool_router",
        should_continue_research,
        {
            "continue": "researcher",
            "done": "critic",
        }
    )

    # Critic can loop back to researcher if quality is insufficient
    graph.add_conditional_edges(
        "critic",
        should_retry_critique,
        {
            "retry": "researcher",   # Self-correction loop
            "accept": "reporter",
        }
    )

    graph.add_edge("reporter", END)
    return graph.compile(checkpointer=checkpointer)
