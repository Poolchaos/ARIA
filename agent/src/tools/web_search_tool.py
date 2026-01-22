# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Web search tool for ARIA using DuckDuckGo."""
from typing import Any, Dict, Optional
from .base import Tool, ToolResult


class WebSearchTool(Tool):
    """Performs web searches to answer questions with current information."""

    @property
    def description(self) -> str:
        return "Search the web for current information, facts, or answers to questions. Use this when you need up-to-date information or when answering questions about current events, recent developments, or topics you're uncertain about."

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query - be specific and use keywords"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of search results to return (1-10)",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 10
                }
            },
            "required": ["query"]
        }

    async def execute(
        self,
        query: str,
        max_results: int = 5,
        **kwargs
    ) -> ToolResult:
        """Perform web search using DuckDuckGo."""
        try:
            from duckduckgo_search import DDGS

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

                if not results:
                    return ToolResult(
                        success=True,
                        data={
                            "query": query,
                            "results": [],
                            "message": "No results found"
                        }
                    )

                # Format results
                formatted_results = []
                for r in results[:max_results]:
                    formatted_results.append({
                        "title": r.get("title", ""),
                        "snippet": r.get("body", ""),
                        "url": r.get("href", ""),
                    })

                return ToolResult(
                    success=True,
                    data={
                        "query": query,
                        "results": formatted_results,
                        "count": len(formatted_results)
                    }
                )

        except ImportError:
            return ToolResult(
                success=False,
                data=None,
                error="duckduckgo-search library not installed. Run: pip install duckduckgo-search"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"Search failed: {str(e)}"
            )
