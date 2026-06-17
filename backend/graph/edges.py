from .state import AgentState

def should_continue_research(state: AgentState) -> str:
    if state.get("iteration_count", 0) >= state.get("max_iterations", 3):
        return "done"
    findings = state.get("research_findings", [])
    if len(findings) < 3:
        return "continue"
    return "done"

def should_retry_critique(state: AgentState) -> str:
    if state.get("critique_passed", False):
        return "accept"
    if state.get("iteration_count", 0) >= state.get("max_iterations", 3):
        return "accept"
    return "retry"
