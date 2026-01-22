# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Time and date tool for ARIA."""
from datetime import datetime
from typing import Any, Dict
from .base import Tool, ToolResult


class TimeTool(Tool):
    """Provides current time and date information."""

    @property
    def description(self) -> str:
        return "Get current time, date, or day of week"

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "format": {
                    "type": "string",
                    "enum": ["time", "date", "datetime", "day"],
                    "description": "What information to return: time (HH:MM), date (YYYY-MM-DD), datetime (both), or day (day of week)"
                },
                "timezone": {
                    "type": "string",
                    "description": "Timezone (e.g., 'America/New_York'). Defaults to local time.",
                    "default": "local"
                }
            },
            "required": ["format"]
        }

    async def execute(self, format: str = "datetime", timezone: str = "local", **kwargs) -> ToolResult:
        """Get current time/date information."""
        try:
            now = datetime.now()

            if format == "time":
                result = now.strftime("%I:%M %p")
            elif format == "date":
                result = now.strftime("%Y-%m-%d")
            elif format == "day":
                result = now.strftime("%A")
            else:  # datetime
                result = now.strftime("%A, %B %d, %Y at %I:%M %p")

            return ToolResult(
                success=True,
                data={
                    "formatted": result,
                    "timestamp": now.isoformat(),
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"Failed to get time: {str(e)}"
            )
