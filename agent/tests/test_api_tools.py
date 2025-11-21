"""Tests for weather and news tools with mocked APIs."""
import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tools import WeatherTool, NewsTool, WebSearchTool, ToolResult


class TestWeatherTool:
    """Test cases for WeatherTool."""

    @pytest.fixture
    def weather_tool(self, mock_env_vars):
        """Create weather tool with mocked environment."""
        return WeatherTool()

    @pytest.fixture
    def mock_weather_response(self):
        """Mock OpenWeatherMap API response."""
        return {
            "main": {
                "temp": 72.5,
                "feels_like": 70.2,
                "humidity": 65,
                "pressure": 1013
            },
            "weather": [
                {"description": "partly cloudy"}
            ],
            "wind": {
                "speed": 10.5
            },
            "name": "San Francisco"
        }

    @pytest.mark.asyncio
    async def test_get_weather_success(self, weather_tool, mock_weather_response, mock_env_vars):
        """Test successful weather fetch."""
        with patch("httpx.AsyncClient") as mock_client_class:
            # Mock the async context manager and response
            mock_client = AsyncMock()
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_weather_response  # json() is sync in httpx!
            mock_response.raise_for_status = lambda: None  # raise_for_status() is also sync
            
            # client.get() is async, so it returns a coroutine
            async def mock_get(*args, **kwargs):
                return mock_response
            
            mock_client.get = mock_get
            mock_client.__aenter__.return_value = mock_client
            mock_client.__aexit__.return_value = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await weather_tool.execute(location="San Francisco")

            assert result.success is True
            assert result.data["location"] == "San Francisco"
            assert result.data["temperature"] == 72.5
            assert result.data["feels_like"] == 70.2
            assert result.data["description"] == "partly cloudy"
            assert result.data["humidity"] == 65
            assert result.data["wind_speed"] == 10.5

    @pytest.mark.asyncio
    async def test_get_weather_api_error(self, weather_tool, mock_env_vars):
        """Test weather fetch with API error."""
        with patch("httpx.AsyncClient.get") as mock_get:
            mock_get.side_effect = Exception("API unavailable")

            result = await weather_tool.execute(location="Unknown City")

            assert result.success is False
            assert result.error is not None
            assert "API unavailable" in result.error

    @pytest.mark.asyncio
    async def test_get_weather_missing_location(self, weather_tool):
        """Test weather fetch without location."""
        # Should raise TypeError for missing required parameter
        with pytest.raises(TypeError):
            await weather_tool.execute()

    def test_weather_tool_properties(self, weather_tool):
        """Test weather tool metadata."""
        assert weather_tool.name == "weather"
        assert "weather" in weather_tool.description.lower()

        schema = weather_tool.parameters_schema
        assert "location" in schema["properties"]
        assert "location" in schema["required"]


class TestNewsTool:
    """Test cases for NewsTool."""

    @pytest.fixture
    def news_tool(self, mock_env_vars):
        """Create news tool with mocked environment."""
        return NewsTool()

    @pytest.fixture
    def mock_news_response(self):
        """Mock NewsAPI response."""
        return {
            "status": "ok",
            "totalResults": 2,
            "articles": [
                {
                    "title": "Breaking News 1",
                    "description": "First article description",
                    "source": {"name": "News Source 1"},
                    "publishedAt": "2024-01-15T10:00:00Z",
                    "url": "https://example.com/article1"
                },
                {
                    "title": "Breaking News 2",
                    "description": "Second article description",
                    "source": {"name": "News Source 2"},
                    "publishedAt": "2024-01-15T09:00:00Z",
                    "url": "https://example.com/article2"
                }
            ]
        }

    @pytest.mark.asyncio
    async def test_get_news_by_query(self, news_tool, mock_news_response, mock_env_vars):
        """Test fetching news by search query."""
        with patch("httpx.AsyncClient") as mock_client_class:
            # Mock the async context manager and response
            mock_client = AsyncMock()
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_news_response
            mock_response.raise_for_status = lambda: None
            
            async def mock_get(*args, **kwargs):
                return mock_response
            
            mock_client.get = mock_get
            mock_client.__aenter__.return_value = mock_client
            mock_client.__aexit__.return_value = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await news_tool.execute(query="technology")

            assert result.success is True
            assert len(result.data["articles"]) == 2
            assert result.data["articles"][0]["title"] == "Breaking News 1"
            assert result.data["total_results"] == 2

    @pytest.mark.asyncio
    async def test_get_news_by_category(self, news_tool, mock_news_response, mock_env_vars):
        """Test fetching news by category."""
        with patch("httpx.AsyncClient") as mock_client_class:
            # Mock the async context manager and response
            mock_client = AsyncMock()
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_news_response
            mock_response.raise_for_status = lambda: None
            
            async def mock_get(*args, **kwargs):
                return mock_response
            
            mock_client.get = mock_get
            mock_client.__aenter__.return_value = mock_client
            mock_client.__aexit__.return_value = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await news_tool.execute(category="business")

            assert result.success is True
            assert len(result.data["articles"]) == 2

    @pytest.mark.asyncio
    async def test_get_news_limit_results(self, news_tool, mock_news_response, mock_env_vars):
        """Test limiting number of news results."""
        with patch("httpx.AsyncClient") as mock_client_class:
            # Mock the async context manager and response
            mock_client = AsyncMock()
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_news_response
            mock_response.raise_for_status = lambda: None
            
            async def mock_get(*args, **kwargs):
                return mock_response
            
            mock_client.get = mock_get
            mock_client.__aenter__.return_value = mock_client
            mock_client.__aexit__.return_value = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await news_tool.execute(query="AI", limit=1)

            assert result.success is True
            # Should only return 1 article even though API returned 2
            assert len(result.data["articles"]) <= 1

    @pytest.mark.asyncio
    async def test_get_news_api_error(self, news_tool, mock_env_vars):
        """Test news fetch with API error."""
        with patch("httpx.AsyncClient.get") as mock_get:
            mock_get.side_effect = Exception("News API error")

            result = await news_tool.execute(query="test")

            assert result.success is False
            assert "News API error" in result.error

    def test_news_tool_properties(self, news_tool):
        """Test news tool metadata."""
        assert news_tool.name == "news"
        assert "news" in news_tool.description.lower()

        schema = news_tool.parameters_schema
        assert "query" in schema["properties"]
        assert "category" in schema["properties"]
        assert "limit" in schema["properties"]


class TestWebSearchTool:
    """Test cases for WebSearchTool."""

    @pytest.fixture
    def search_tool(self):
        return WebSearchTool()

    @pytest.mark.asyncio
    async def test_web_search_success(self, search_tool):
        """Test successful web search."""
        mock_results = [
            {
                "title": "Result 1",
                "href": "https://example.com/1",
                "body": "Description of result 1"
            },
            {
                "title": "Result 2",
                "href": "https://example.com/2",
                "body": "Description of result 2"
            }
        ]

        with patch("duckduckgo_search.DDGS") as mock_ddgs:
            mock_instance = mock_ddgs.return_value.__enter__.return_value
            mock_instance.text.return_value = mock_results

            result = await search_tool.execute(query="Python programming")

            assert result.success is True
            assert len(result.data["results"]) == 2
            assert result.data["results"][0]["title"] == "Result 1"
            assert result.data["results"][0]["url"] == "https://example.com/1"

    @pytest.mark.asyncio
    async def test_web_search_limit_results(self, search_tool):
        """Test limiting search results."""
        mock_results = [{"title": f"Result {i}", "href": f"https://example.com/{i}", "body": f"Desc {i}"}
                       for i in range(10)]

        with patch("duckduckgo_search.DDGS") as mock_ddgs:
            mock_instance = mock_ddgs.return_value.__enter__.return_value
            mock_instance.text.return_value = mock_results

            result = await search_tool.execute(query="test", max_results=3)

            assert result.success is True
            assert len(result.data["results"]) == 3

    @pytest.mark.asyncio
    async def test_web_search_error(self, search_tool):
        """Test web search with error."""
        with patch("duckduckgo_search.DDGS") as mock_ddgs:
            mock_ddgs.return_value.__enter__.side_effect = Exception("Search failed")

            result = await search_tool.execute(query="test")

            assert result.success is False
            assert "Search failed" in result.error

    @pytest.mark.asyncio
    async def test_web_search_missing_query(self, search_tool):
        """Test search without query."""
        # Should raise TypeError for missing required parameter
        with pytest.raises(TypeError):
            await search_tool.execute()

    def test_web_search_tool_properties(self, search_tool):
        """Test web search tool metadata."""
        assert search_tool.name == "websearch"
        assert "search" in search_tool.description.lower()

        schema = search_tool.parameters_schema
        assert "query" in schema["properties"]
        assert "query" in schema["required"]
        assert "max_results" in schema["properties"]
