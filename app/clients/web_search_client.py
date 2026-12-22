import httpx

from app.core.config import settings

class WebSearchClient:
    BASE_URL = settings.TAVILY_URL

    def __init__(self):
        self.api_key = settings.TAVILY_API_KEY

    async def search(
        self,
        query: str,
        max_results: int = 5,
    ) -> list[dict]:

        if not self.api_key:
            raise RuntimeError("TAVILY_API_KEY is not configured")

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_answer": False,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.BASE_URL,
                json=payload,
            )

            response.raise_for_status()
            data = response.json()

        results = []

        for item in data.get("results", []):
            results.append({
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content"),
                "score": item.get("score"),
            })

        return results