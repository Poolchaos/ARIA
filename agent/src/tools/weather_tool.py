# Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
# Licensed under PolyForm Noncommercial License 1.0.0
# Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
"""Weather tool for ARIA using OpenWeatherMap API."""
import os
from typing import Any, Dict
from .base import Tool, ToolResult


class WeatherTool(Tool):
    """Provides current weather and forecast information."""

    def __init__(self):
        super().__init__()
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5"

    @property
    def description(self) -> str:
        return "Get current weather conditions or forecast for a location"

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City name or 'city, country code' (e.g., 'London' or 'New York, US')"
                },
                "forecast": {
                    "type": "boolean",
                    "description": "If true, return 5-day forecast instead of current weather",
                    "default": False
                },
                "units": {
                    "type": "string",
                    "enum": ["metric", "imperial"],
                    "description": "Temperature units (metric = Celsius, imperial = Fahrenheit)",
                    "default": "imperial"
                }
            },
            "required": ["location"]
        }

    async def execute(
        self,
        location: str,
        forecast: bool = False,
        units: str = "imperial",
        **kwargs
    ) -> ToolResult:
        """Get weather information for a location."""
        if not self.api_key:
            return ToolResult(
                success=False,
                data=None,
                error="OpenWeatherMap API key not configured"
            )

        try:
            import httpx

            endpoint = "forecast" if forecast else "weather"
            url = f"{self.base_url}/{endpoint}"

            params = {
                "q": location,
                "appid": self.api_key,
                "units": units
            }

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                if forecast:
                    # Process 5-day forecast
                    forecasts = []
                    for item in data["list"][:8]:  # Next 24 hours (3-hour intervals)
                        forecasts.append({
                            "time": item["dt_txt"],
                            "temp": round(item["main"]["temp"]),
                            "description": item["weather"][0]["description"],
                            "humidity": item["main"]["humidity"],
                        })

                    result = {
                        "location": data["city"]["name"],
                        "country": data["city"]["country"],
                        "forecast": forecasts,
                        "units": "°F" if units == "imperial" else "°C"
                    }
                else:
                    # Current weather
                    result = {
                        "location": data["name"],
                        "country": data["sys"]["country"],
                        "temperature": round(data["main"]["temp"]),
                        "feels_like": round(data["main"]["feels_like"]),
                        "description": data["weather"][0]["description"],
                        "humidity": data["main"]["humidity"],
                        "wind_speed": round(data["wind"]["speed"]),
                        "units": "°F" if units == "imperial" else "°C"
                    }

                return ToolResult(success=True, data=result)

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                error = f"Location '{location}' not found"
            else:
                error = f"Weather API error: {e.response.status_code}"
            return ToolResult(success=False, data=None, error=error)

        except Exception as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"Failed to get weather: {str(e)}"
            )
