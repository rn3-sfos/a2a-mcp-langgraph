from httpx import AsyncClient
from pydantic import BaseModel, Field


BASE_URL = "http://10.0.1.1:9081"
ENGINES = ["google"]


class SearchRequest(BaseModel):
    query: str = Field(description="The query to search for.")


class SearchResult(BaseModel):
    url: str = Field(description="The URL of the search result.")
    content: str = Field(description="The content of the search result.")


async def search_web(request: SearchRequest) -> list[SearchResult]:
    """
    A tool to search the internet for current events or latest info.
    """
    async with AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/search",
            params={"q": request.query, "format": "json", "engines": ENGINES},
        )
        response.raise_for_status()
        response = response.json()
        return [
            SearchResult(url=result["url"], content=result["content"])
            for result in response.get("results", [])
            if result["score"] >= 0.5
        ]
