"""Tool definitions for ARIA agent."""
from .base import Tool, ToolResult
from .calendar_tool import CalendarTool
from .time_tool import TimeTool
from .weather_tool import WeatherTool
from .news_tool import NewsTool

__all__ = [
    "Tool",
    "ToolResult",
    "CalendarTool",
    "TimeTool",
    "WeatherTool",
    "NewsTool",
]
