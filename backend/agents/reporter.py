from langchain_groq import ChatGroq
from ..graph.state import AgentState
from ..utils import format_findings
from ..config import settings

llm = ChatGroq(model=settings.GROQ_MODEL_PLANNER, temperature=0.2, api_key=settings.GROQ_API_KEY)

SYSTEM = """You are a professional research analyst. Synthesize the provided 
research findings into a clean, structured markdown report. Include:
- Executive Summary
- Key Findings (with sources)
- Analysis & Insights
- Conclusion
Be concise, factual, and cite sources inline."""

async def run(state: AgentState) -> dict:
    findings = state.get("research_findings", [])
    critique = state.get('critique', 'None')
    
    prompt = f"""
    Query: {state['original_query']}
    Research: {format_findings(findings)}
    Critique feedback: {critique}
    """
    result = await llm.ainvoke([("system", SYSTEM), ("human", prompt)])
    return {"final_report": result.content, "messages": [result]}
