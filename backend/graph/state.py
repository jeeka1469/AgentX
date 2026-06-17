from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    # Task identity
    task_id: str
    session_id: str
    original_query: str

    # Agent outputs
    plan: list[dict]                    
    research_findings: list[dict]       
    tool_calls_log: list[dict]          
    critique: str                       
    critique_passed: bool               
    final_report: str                   

    # Control flow
    iteration_count: int                
    max_iterations: int                 
    error_log: list[str]              

    # Messages for LLM context
    messages: Annotated[list, add_messages]
