# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Tests for tool router and tool integration."""
import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tool_router import ToolRouter
from src.tools import TimeTool, WeatherTool, NewsTool, WebSearchTool, CalendarTool


class TestToolRouter:
    """Test cases for ToolRouter."""

    @pytest.fixture
    def router(self):
        return ToolRouter()

    def test_all_tools_registered(self, router):
        """Test that all tools are registered."""
        expected_tools = ["time", "weather", "news", "websearch", "calendar"]

        for tool_name in expected_tools:
            assert tool_name in router.tools
            assert router.tools[tool_name] is not None

    def test_get_tool_definitions(self, router):
        """Test getting all tool definitions."""
        definitions = router.get_tool_definitions()

        assert len(definitions) == 5
        # Each definition should be a dict with tool info
        assert all(isinstance(tool, dict) for tool in definitions)

    @pytest.mark.asyncio
    async def test_execute_time_tool(self, router):
        """Test executing time tool through router."""
        result = await router.execute_tool("time", {"format": "time"})

        assert result.success is True
        assert "formatted" in result.data

    @pytest.mark.asyncio
    async def test_execute_unknown_tool(self, router):
        """Test executing non-existent tool."""
        result = await router.execute_tool("unknown_tool", {})

        assert result.success is False
        assert "not found" in result.error.lower()

    @pytest.mark.asyncio
    async def test_execute_tool_with_error(self, router):
        """Test tool execution with invalid parameters."""
        # Weather tool requires location
        result = await router.execute_tool("weather", {})

        assert result.success is False

    def test_tool_router_has_definitions(self, router):
        """Test that router can provide tool definitions."""
        definitions = router.get_tool_definitions()
        assert len(definitions) == 5

        # Verify we can access tool instances
        for tool_def in definitions:
            assert isinstance(tool_def, dict)


class TestToolIntegration:
    """Integration tests for multiple tools."""

    @pytest.fixture
    def router(self):
        return ToolRouter()

    @pytest.mark.asyncio
    async def test_sequential_tool_execution(self, router):
        """Test executing multiple tools sequentially."""
        # Execute time tool
        time_result = await router.execute_tool("time", {"format": "time"})
        assert time_result.success is True

        # Execute same tool with different parameters
        date_result = await router.execute_tool("time", {"format": "date"})
        assert date_result.success is True

        # Results should be different
        assert time_result.data["formatted"] != date_result.data["formatted"]

    @pytest.mark.asyncio
    async def test_tool_error_handling(self, router):
        """Test that tool errors don't crash router."""
        # First tool succeeds
        result1 = await router.execute_tool("time", {"format": "time"})
        assert result1.success is True

        # Second tool fails (invalid parameters)
        result2 = await router.execute_tool("weather", {})
        assert result2.success is False

        # Third tool should still work
        result3 = await router.execute_tool("time", {"format": "date"})
        assert result3.success is True

    def test_tool_definitions_match_tools(self, router):
        """Test that tool definitions match registered tools."""
        # Verify all registered tools are accessible
        assert len(router.tools) == 5

        # Each tool should have required properties
        for tool_name, tool in router.tools.items():
            assert hasattr(tool, 'name')
            assert hasattr(tool, 'description')
            assert hasattr(tool, 'parameters_schema')
