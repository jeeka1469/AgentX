from langchain_groq import ChatGroq
from ..graph.state import AgentState
from ..utils import parse_json_from_llm, format_findings
from ..config import settings

# Use cheaper model for critique — reduces cost significantly
llm = ChatGroq(model=settings.GROQ_MODEL_CRITIC, temperature=0, api_key=settings.GROQ_API_KEY)

SYSTEM = """You are a quality assurance critic. Review the research findings 
and assess whether they adequately answer the original query.

Respond with JSON:
{
  "passed": true/false,
  "score": 1-10,
  "critique": "detailed feedback",
  "missing": ["what's still needed"]
}

Be strict. Only pass if score >= 7 and the core query is fully addressed."""

async def run(state: AgentState) -> dict:
    prompt = f"""
    Original query: {state['original_query']}
    
    Research findings:
    {format_findings(state.get('research_findings', []))}
    """
    result = await llm.ainvoke([("system", SYSTEM), ("human", prompt)])
    
    assessment = parse_json_from_llm(result.content)
    passed = assessment.get("passed", False) if isinstance(assessment, dict) else False
    critique = assessment.get("critique", "Failed to parse critique.") if isinstance(assessment, dict) else str(assessment)

    return {
        "critique": critique,
        "critique_passed": passed,
        "messages": [result],
    }
