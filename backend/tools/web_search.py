from tavily import AsyncTavilyClient
from ..config import settings

class WebSearchTool:
    def __init__(self):
        self.client = AsyncTavilyClient(api_key=settings.TAVILY_API_KEY)

    async def run(self, query: str, max_results: int = 2) -> list[dict]:
        response = await self.client.search(
            query=query,
            max_results=max_results,
            include_raw_content=False,
        )
        return [
            {"title": r["title"], "url": r["url"], "content": r["content"]}
            for r in response["results"]
        ]
