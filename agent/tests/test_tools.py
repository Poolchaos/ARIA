# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Tests for ARIA agent tools."""
import pytest
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tools import TimeTool, ToolResult


class TestTimeTool:
    """Test cases for TimeTool."""

    @pytest.fixture
    def time_tool(self):
        return TimeTool()

    @pytest.mark.asyncio
    async def test_get_time_format(self, time_tool):
        """Test getting current time."""
        result = await time_tool.execute(format="time")

        assert isinstance(result, ToolResult)
        assert result.success is True
        assert result.error is None
        assert "formatted" in result.data
        assert "timestamp" in result.data
        # Check format matches HH:MM AM/PM
        assert ":" in result.data["formatted"]

    @pytest.mark.asyncio
    async def test_get_date_format(self, time_tool):
        """Test getting current date."""
        result = await time_tool.execute(format="date")

        assert result.success is True
        assert "formatted" in result.data
        # Check format matches YYYY-MM-DD
        assert "-" in result.data["formatted"]
        assert len(result.data["formatted"]) == 10

    @pytest.mark.asyncio
    async def test_get_datetime_format(self, time_tool):
        """Test getting datetime."""
        result = await time_tool.execute(format="datetime")

        assert result.success is True
        assert "formatted" in result.data
        # Should contain day name, date and time
        assert "," in result.data["formatted"]
        assert "at" in result.data["formatted"]

    @pytest.mark.asyncio
    async def test_get_day_format(self, time_tool):
        """Test getting day of week."""
        result = await time_tool.execute(format="day")

        assert result.success is True
        assert "formatted" in result.data
        # Should be one of the weekdays
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        assert result.data["formatted"] in days

    @pytest.mark.asyncio
    async def test_default_format(self, time_tool):
        """Test default format (datetime)."""
        result = await time_tool.execute()

        assert result.success is True
        # Default should be datetime
        assert "," in result.data["formatted"]
        assert "at" in result.data["formatted"]

    def test_tool_properties(self, time_tool):
        """Test tool metadata."""
        assert time_tool.name == "time"
        assert "time" in time_tool.description.lower()

        schema = time_tool.parameters_schema
        assert schema["type"] == "object"
        assert "format" in schema["properties"]
        assert "format" in schema["required"]
