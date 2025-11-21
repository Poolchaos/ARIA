"""Voice service for speech recognition, synthesis, and LLM integration."""
import asyncio
from typing import Optional, Dict, Any, List
import os
import base64
import json
from .tool_router import ToolRouter


class VoiceService:
    """Handles voice processing including STT, TTS, and LLM responses."""

    def __init__(self):
        self.claude_api_key = os.getenv("CLAUDE_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.tool_router = ToolRouter()

    async def transcribe_audio(self, audio_data: bytes) -> str:
        """
        Convert speech audio to text using Groq Whisper API.

        Args:
            audio_data: Raw audio data in WebM format

        Returns:
            Transcribed text
        """
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY not configured")

        try:
            import httpx

            # Groq Whisper API endpoint
            url = "https://api.groq.com/openai/v1/audio/transcriptions"

            files = {
                "file": ("audio.webm", audio_data, "audio/webm"),
                "model": (None, "whisper-large-v3"),
                "response_format": (None, "json"),
                "language": (None, "en"),
            }

            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, files=files, headers=headers)
                response.raise_for_status()
                result = response.json()

                return result.get("text", "")

        except Exception as e:
            print(f"Transcription error: {e}")
            raise Exception(f"Failed to transcribe audio: {str(e)}")

    async def get_llm_response(
        self,
        prompt: str,
        provider: str = "claude",
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Get LLM response to user input.

        Args:
            prompt: User's transcribed speech
            provider: LLM provider (claude, gemini, openai)
            context: User and household context

        Returns:
            LLM response text
        """
        if provider == "claude":
            return await self._get_claude_response(prompt, context)
        elif provider == "gemini":
            return await self._get_gemini_response(prompt, context)
        elif provider == "openai":
            return await self._get_openai_response(prompt, context)
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")

    async def _get_claude_response(self, prompt: str, context: Optional[Dict] = None) -> str:
        """Get response from Claude API with tool support."""
        if not self.claude_api_key:
            raise ValueError("CLAUDE_API_KEY not configured")

        try:
            import httpx

            url = "https://api.anthropic.com/v1/messages"
            system_prompt = self._build_system_prompt(context)

            headers = {
                "x-api-key": self.claude_api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            }

            # Get tool definitions
            tools = self._get_claude_tools()

            data = {
                "model": "claude-3-5-sonnet-20241022",
                "max_tokens": 1024,
                "system": system_prompt,
                "messages": [{"role": "user", "content": prompt}],
                "tools": tools,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()

                # Check if Claude wants to use a tool
                content = result["content"]

                for block in content:
                    if block["type"] == "tool_use":
                        # Execute the tool
                        tool_result = await self.tool_router.execute_tool(
                            block["name"],
                            block["input"]
                        )

                        # Send tool result back to Claude
                        tool_result_data = {
                            "model": "claude-3-5-sonnet-20241022",
                            "max_tokens": 1024,
                            "system": system_prompt,
                            "messages": [
                                {"role": "user", "content": prompt},
                                {"role": "assistant", "content": content},
                                {
                                    "role": "user",
                                    "content": [{
                                        "type": "tool_result",
                                        "tool_use_id": block["id"],
                                        "content": json.dumps(tool_result.data) if tool_result.success else tool_result.error
                                    }]
                                }
                            ],
                            "tools": tools,
                        }

                        # Get final response with tool result
                        response2 = await client.post(url, json=tool_result_data, headers=headers)
                        response2.raise_for_status()
                        result2 = response2.json()

                        # Extract text response
                        for block2 in result2["content"]:
                            if block2["type"] == "text":
                                return block2["text"]

                # No tool use, return text response
                for block in content:
                    if block["type"] == "text":
                        return block["text"]

                return result["content"][0]["text"]

        except Exception as e:
            print(f"Claude API error: {e}")
            return "I'm sorry, I encountered an error processing your request."

    def _get_claude_tools(self) -> List[Dict]:
        """Convert tool definitions to Claude's format."""
        claude_tools = []
        for tool_def in self.tool_router.get_tool_definitions():
            claude_tools.append({
                "name": tool_def["name"],
                "description": tool_def["description"],
                "input_schema": tool_def["parameters"]
            })
        return claude_tools

    async def _get_gemini_response(self, prompt: str, context: Optional[Dict] = None) -> str:
        """Get response from Gemini API."""
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not configured")

        try:
            import httpx

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_api_key}"

            system_prompt = self._build_system_prompt(context)

            headers = {
                "Content-Type": "application/json",
            }

            data = {
                "contents": [{
                    "parts": [{
                        "text": f"{system_prompt}\n\nUser: {prompt}"
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 1024,
                }
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()

                return result["candidates"][0]["content"]["parts"][0]["text"]

        except Exception as e:
            print(f"Gemini API error: {e}")
            return "I'm sorry, I encountered an error processing your request."

    async def _get_openai_response(self, prompt: str, context: Optional[Dict] = None) -> str:
        """Get response from OpenAI API."""
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY not configured")

        try:
            import httpx

            url = "https://api.openai.com/v1/chat/completions"

            system_prompt = self._build_system_prompt(context)

            headers = {
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json",
            }

            data = {
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 1024,
                "temperature": 0.7,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=data, headers=headers)
                response.raise_for_status()
                result = response.json()

                return result["choices"][0]["message"]["content"]

        except Exception as e:
            print(f"OpenAI API error: {e}")
            return "I'm sorry, I encountered an error processing your request."

    def _build_system_prompt(self, context: Optional[Dict] = None) -> str:
        """Build system prompt with user context."""
        base_prompt = (
            "You are ARIA, a helpful voice assistant for managing household tasks, "
            "calendar events, shopping lists, and budgets. You provide concise, "
            "natural responses optimized for voice interaction. Keep responses brief "
            "and conversational."
        )

        if context:
            user_name = context.get("userName", "there")
            base_prompt += f"\n\nYou are speaking with {user_name}."

        return base_prompt

    async def synthesize_speech(
        self,
        text: str,
        voice_name: str = "en-US-AriaNeural",
        pitch: float = 1.0,
        rate: float = 1.0,
        volume: float = 1.0,
    ) -> bytes:
        """
        Convert text to speech using edge-tts (Microsoft Edge TTS).

        Args:
            text: Text to convert to speech
            voice_name: Voice to use
            pitch: Pitch adjustment (0.5 - 2.0)
            rate: Speed adjustment (0.5 - 2.0)
            volume: Volume adjustment (0.0 - 1.0)

        Returns:
            Audio data in MP3 format
        """
        try:
            import edge_tts
            import tempfile

            # Create temporary file for audio
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
                tmp_path = tmp_file.name

            # Convert parameters to SSML-style adjustments
            pitch_str = f"{int((pitch - 1.0) * 50):+d}Hz"
            rate_str = f"{int((rate - 1.0) * 100):+d}%"
            volume_str = f"{int(volume * 100)}%"

            # Generate speech
            communicate = edge_tts.Communicate(
                text,
                voice_name,
                pitch=pitch_str,
                rate=rate_str,
                volume=volume_str,
            )

            await communicate.save(tmp_path)

            # Read the generated audio
            with open(tmp_path, "rb") as f:
                audio_data = f.read()

            # Clean up
            os.unlink(tmp_path)

            return audio_data

        except Exception as e:
            print(f"TTS error: {e}")
            raise Exception(f"Failed to synthesize speech: {str(e)}")
