# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Base tool definition for ARIA agent."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class ToolResult:
    """Result from tool execution."""
    success: bool
    data: Any
    error: Optional[str] = None


class Tool(ABC):
    """Base class for all ARIA tools."""

    def __init__(self):
        self.name = self.__class__.__name__.replace("Tool", "").lower()

    @property
    @abstractmethod
    def description(self) -> str:
        """Human-readable description of what the tool does."""
        pass

    @property
    @abstractmethod
    def parameters_schema(self) -> Dict[str, Any]:
        """JSON schema for tool parameters."""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """Execute the tool with given parameters."""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Convert tool definition to dict for LLM function calling."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters_schema,
        }
