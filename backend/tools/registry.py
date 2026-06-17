from .web_search import WebSearchTool
from .scraper import ScraperTool
from .calculator import CalculatorTool
from .summarizer import SummarizerTool

TOOL_MAP = {
    "web_search":  WebSearchTool(),
    "scraper":     ScraperTool(),
    "calculator":  CalculatorTool(),
    "summarizer":  SummarizerTool(),
}

class ToolRegistry:
    async def dispatch(self, tool_name: str, task_id: str, **kwargs) -> dict:
        if tool_name not in TOOL_MAP:
            return {"error": f"Unknown tool: {tool_name}"}
        tool = TOOL_MAP[tool_name]
        try:
            result = await tool.run(**kwargs)
            return {"tool": tool_name, "success": True, "data": result}
        except Exception as e:
            return {"tool": tool_name, "success": False, "error": str(e)}
