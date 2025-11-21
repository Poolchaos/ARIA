"""Tool definitions for ARIA agent."""
from .base import Tool, ToolResult
from .calendar_tool import CalendarTool
from .time_tool import TimeTool
from .weather_tool import WeatherTool
from .news_tool import NewsTool
from .web_search_tool import WebSearchTool

__all__ = [
    "Tool",
    "ToolResult",
    "CalendarTool",
    "TimeTool",
    "WeatherTool",
    "NewsTool",
    "WebSearchTool",
]
