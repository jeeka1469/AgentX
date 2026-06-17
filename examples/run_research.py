import httpx
import asyncio
import sys

API_URL = "http://localhost:8000/api/v1"

async def main():
    query = "What are the latest developments in AI agent orchestration frameworks?"
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    
    print(f"Submitting task: {query}")
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_URL}/run", json={"query": query})
        data = res.json()
        task_id = data["task_id"]
        print(f"Task ID: {task_id}")
        
        print("Streaming events...")
        try:
            async with client.stream("GET", f"{API_URL}/stream/{task_id}", timeout=None) as stream:
                async for chunk in stream.aiter_text():
                    if chunk.strip():
                        print(chunk.strip())
        except httpx.ReadTimeout:
            print("Stream timed out.")

if __name__ == "__main__":
    asyncio.run(main())
