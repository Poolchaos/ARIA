# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""News tool for ARIA using NewsAPI."""
import os
from typing import Any, Dict, Optional
from .base import Tool, ToolResult


class NewsTool(Tool):
    """Provides news headlines and articles."""

    def __init__(self):
        super().__init__()
        self.api_key = os.getenv("NEWS_API_KEY")
        self.base_url = "https://newsapi.org/v2"

    @property
    def description(self) -> str:
        return "Get latest news headlines by category, topic, or source"

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query or topic (e.g., 'technology', 'AI', 'sports')"
                },
                "category": {
                    "type": "string",
                    "enum": ["business", "entertainment", "general", "health", "science", "sports", "technology"],
                    "description": "News category"
                },
                "country": {
                    "type": "string",
                    "description": "2-letter country code (e.g., 'us', 'gb')",
                    "default": "us"
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of articles to return (1-10)",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 10
                }
            }
        }

    async def execute(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        country: str = "us",
        limit: int = 5,
        **kwargs
    ) -> ToolResult:
        """Get news articles."""
        if not self.api_key:
            return ToolResult(
                success=False,
                data=None,
                error="NewsAPI key not configured"
            )

        try:
            import httpx

            # Use different endpoint based on parameters
            if query:
                endpoint = f"{self.base_url}/everything"
                params = {
                    "q": query,
                    "apiKey": self.api_key,
                    "pageSize": limit,
                    "language": "en",
                    "sortBy": "publishedAt"
                }
            else:
                endpoint = f"{self.base_url}/top-headlines"
                params = {
                    "apiKey": self.api_key,
                    "pageSize": limit,
                    "country": country
                }
                if category:
                    params["category"] = category

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(endpoint, params=params)
                response.raise_for_status()
                data = response.json()

                if data["status"] != "ok":
                    return ToolResult(
                        success=False,
                        data=None,
                        error=data.get("message", "NewsAPI error")
                    )

                articles = []
                for article in data["articles"][:limit]:
                    articles.append({
                        "title": article["title"],
                        "description": article.get("description", ""),
                        "source": article["source"]["name"],
                        "url": article["url"],
                        "published": article["publishedAt"],
                    })

                result = {
                    "total": data["totalResults"],
                    "articles": articles,
                    "query": query or category or "top headlines"
                }

                return ToolResult(success=True, data=result)

        except httpx.HTTPStatusError as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"NewsAPI error: {e.response.status_code}"
            )

        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"Failed to get news: {str(e)}"
            )
