# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Tool router for ARIA agent - handles tool selection and execution."""
from typing import Any, Dict, List, Optional
import json
from .tools import Tool, ToolResult, CalendarTool, TimeTool, WeatherTool, NewsTool, WebSearchTool


class ToolRouter:
    """Routes user requests to appropriate tools."""

    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self._register_tools()

    def _register_tools(self):
        """Register all available tools."""
        tools = [
            TimeTool(),
            WeatherTool(),
            NewsTool(),
            WebSearchTool(),
            CalendarTool(),
        ]

        for tool in tools:
            self.tools[tool.name] = tool

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Get all tool definitions for LLM function calling."""
        return [tool.to_dict() for tool in self.tools.values()]

    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> ToolResult:
        """Execute a tool with given parameters."""
        if tool_name not in self.tools:
            return ToolResult(
                success=False,
                data=None,
                error=f"Tool '{tool_name}' not found"
            )

        tool = self.tools[tool_name]

        try:
            result = await tool.execute(**parameters)
            return result
        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"Tool execution failed: {str(e)}"
            )

    def format_tool_result_for_llm(self, result: ToolResult) -> str:
        """Format tool result for inclusion in LLM context."""
        if result.success:
            return f"Tool executed successfully. Result: {json.dumps(result.data, indent=2)}"
        else:
            return f"Tool execution failed. Error: {result.error}"
