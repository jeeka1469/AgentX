from ..graph.state import AgentState

async def run(state: AgentState) -> dict:
    # In our current architecture, the Researcher agent handles all the tool dispatching so this node only acts as an aggregation point before the conditional routing edge.
    return {}
