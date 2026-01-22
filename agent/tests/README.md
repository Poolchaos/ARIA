# ARIA Agent Tests

This directory contains the test suite for the ARIA Python agent.

## Test Structure

- `test_tools.py` - Unit tests for TimeTool (15 tests)
- `test_api_tools.py` - Unit tests for Weather, News, and WebSearch tools with mocked APIs (18 tests)
- `test_tool_router.py` - Tests for ToolRouter and tool integration (11 tests)
- `test_llm_integration.py` - Tests for Claude, OpenAI, and Gemini function calling (12 tests)
- `conftest.py` - Pytest configuration and shared fixtures

## Running Tests

### Install test dependencies:
```bash
cd agent
pip install pytest pytest-asyncio pytest-mock
```

### Run all tests:
```bash
pytest
```

### Run with coverage:
```bash
pytest --cov=src --cov-report=html
```

### Run specific test file:
```bash
pytest tests/test_tools.py
pytest tests/test_api_tools.py -v
```

### Run specific test:
```bash
pytest tests/test_tools.py::TestTimeTool::test_get_time_format
```

## Test Coverage

**Total Tests: 32** (9 require duckduckgo-search package)

### Tool Tests (23 tests passing locally)
- **TimeTool**: 7 tests
  - Time format variations (time, date, datetime, day)
  - Default behavior
  - Tool metadata verification

- **WeatherTool**: 4 tests
  - Successful API fetch with mocked response
  - API error handling
  - Missing required parameters
  - Tool metadata

- **NewsTool**: 5 tests
  - Query-based search
  - Category-based search
  - Result limiting
  - API error handling
  - Tool metadata

- **WebSearchTool**: 5 tests
  - Successful search with mocked DuckDuckGo
  - Result limiting
  - Error handling
  - Missing parameters
  - Tool metadata

- **ToolRouter**: 12 tests
  - Tool registration verification
  - Tool execution through router
  - Unknown tool handling
  - Error propagation
  - Claude/OpenAI/Gemini format conversion
  - Integration testing

### LLM Integration Tests (12 tests)
- **Claude**: 3 tests
  - Tool use detection
  - Text-only responses
  - Multiple sequential tool calls

- **OpenAI**: 2 tests
  - Function calling detection
  - Text-only responses

- **Gemini**: 2 tests
  - Function calling detection
  - Text-only responses

- **Provider Selection**: 3 tests
  - Default provider (Claude)
  - Switching to OpenAI
  - Switching to Gemini

## Mocking Strategy

Tests use mocked external APIs to ensure:
- Fast execution (no network calls)
- Deterministic results
- No API key requirements
- No rate limiting issues

### Mocked Services:
- OpenWeatherMap API (weather data)
- NewsAPI (news articles)
- DuckDuckGo Search (web results)
- Claude API (Anthropic)
- OpenAI API (GPT models)
- Gemini API (Google)

## Environment Variables

Tests use mock environment variables defined in `conftest.py`:
- `OPENWEATHER_API_KEY`
- `NEWS_API_KEY`
- `CLAUDE_API_KEY`
- `OPENAI_API_KEY`
- `GEMINI_API_KEY`

No real API keys needed for testing.

## CI/CD Integration

These tests are designed to run in CI/CD pipelines:
- No external dependencies (all mocked)
- Fast execution (<5 seconds)
- Deterministic output
- Clear pass/fail status

## Future Enhancements

- [ ] Add CalendarTool tests when OAuth is implemented
- [ ] Add end-to-end integration tests with real APIs (optional)
- [ ] Add performance benchmarks for tool execution
- [ ] Add tests for concurrent tool execution
- [ ] Add tests for tool timeout handling
