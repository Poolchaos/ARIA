# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Tests for VoiceService initialization and basic functionality."""
import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.voice_service import VoiceService


class TestVoiceServiceInitialization:
    """Test VoiceService setup and configuration."""

    @pytest.fixture
    def voice_service(self, mock_env_vars):
        """Create VoiceService with mocked environment."""
        return VoiceService()

    def test_voice_service_creation(self, voice_service):
        """Test that VoiceService initializes properly."""
        assert voice_service is not None
        assert hasattr(voice_service, 'tool_router')

    def test_api_keys_configured(self, voice_service):
        """Test that API keys are loaded from environment."""
        assert voice_service.claude_api_key == "test_claude_key"
        assert voice_service.openai_api_key == "test_openai_key"
        assert voice_service.gemini_api_key == "test_gemini_key"

    def test_tool_router_initialized(self, voice_service):
        """Test that tool router is set up."""
        assert voice_service.tool_router is not None
        # Verify tools are registered
        assert len(voice_service.tool_router.tools) == 5
