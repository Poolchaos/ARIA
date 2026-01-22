# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Pytest configuration and fixtures."""
import pytest
import asyncio


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Mock environment variables for testing."""
    monkeypatch.setenv("OPENWEATHER_API_KEY", "test_weather_key")
    monkeypatch.setenv("NEWS_API_KEY", "test_news_key")
    monkeypatch.setenv("CLAUDE_API_KEY", "test_claude_key")
    monkeypatch.setenv("OPENAI_API_KEY", "test_openai_key")
    monkeypatch.setenv("GEMINI_API_KEY", "test_gemini_key")
