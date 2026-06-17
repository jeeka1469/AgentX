from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from ..graph.state import AgentState
from ..utils import parse_json_from_llm
from ..config import settings

llm = ChatGroq(model=settings.GROQ_MODEL_PLANNER, temperature=0, api_key=settings.GROQ_API_KEY)

SYSTEM = """You are a research planning expert. Given a user query, break it 
into 3-5 specific, actionable research subtasks. Return JSON with key "plan" 
containing a list of subtask objects with fields: id, task, priority."""

async def run(state: AgentState) -> dict:
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM),
        ("human", "Query: {query}")
    ])
    chain = prompt | llm
    result = await chain.ainvoke({"query": state["original_query"]})
    
    # Parse JSON from LLM response
    parsed = parse_json_from_llm(result.content)
    plan = parsed.get("plan", []) if isinstance(parsed, dict) else []
    
    return {
        "plan": plan,
        "iteration_count": 0,
        "messages": [result]
    }
