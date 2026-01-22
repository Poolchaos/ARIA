# ARIA: Adaptive Responsive Intelligence Assistant

🚧 **WORK IN PROGRESS** - Expect breaking changes, incomplete features, and active development

**A privacy-first, multi-user household voice assistant with voice authentication and hands-free navigation**

[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm%20Noncommercial-red.svg)](LICENSE)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-blue)](https://www.typescriptlang.org/)
[![React](https://img.shields.io/badge/React-19-61dafb)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ed)](https://www.docker.com/)

> ⚠️ **Beta Software**: This is experimental software under active development. Features may be incomplete, APIs may change, and bugs are expected. Use at your own risk.

ARIA is a self-hosted voice assistant designed for small households (2-5 members) to coordinate calendars, manage tasks, share shopping lists, track budgets, and stay organized—all through natural conversation.

**Key Features:**
- 🎙️ **Voice Authentication**: Particle-based visual auth system with voice guidance
- 🗣️ **Hands-Free Navigation**: Wake-word activation, voice command confirmation
- 🔒 **Privacy-First**: Self-hosted, zero telemetry, all data stays local
- 🎨 **Audio-Reactive UI**: Real-time soundwave visualization synced to voice

## Features

### Voice Interaction
- **Natural Conversation:** Wake-word activation ("Hi ARIA"), voice command confirmation flow
- **Neural Voice Synthesis:** Azure/Google TTS with natural neural voices (optional, free tier available)
- **Audio-Reactive Visualization:** Real-time soundwave particles synced to ARIA's speech
- **Smart Echo Prevention:** Filters self-hearing to prevent infinite loops
- **Voice Activity Detection:** Interrupts supported, continuous listening mode

### User Experience
- **Particle-Based Auth:** Beautiful animated login/register with voice guidance
- **Confirmation Flow:** Voice or click to confirm/retry/cancel commands
- **Multi-User Support:** Separate personal data, shared household resources
- **Mobile-First UI:** Responsive design with light/dark themes
- **Privacy-First:** Self-hosted, zero telemetry, you own your data

### Integrations
- **Multi-LLM Support:** Claude, Gemini, OpenAI, or local models (Ollama)
- **TTS Options:** Azure TTS (natural), Google TTS (natural), or Web Speech API (fallback)
- **Intent Recognition:** LLM-powered command understanding and routing
- **Action Handlers:** Weather, navigation, settings, calendar, shopping lists (expandable)

## Tech Stack

- **Frontend:** React 19 + TypeScript + Vite + TailwindCSS + Three.js
- **Backend:** Node.js + Express + Prisma (MongoDB)
- **Agent:** Python + FastAPI + LangChain
- **Deployment:** Docker Compose (single command setup)

## Quick Start

```bash
# Clone repository
git clone https://github.com/yourusername/ARIA.git
cd ARIA

# Setup environment
cp .env.example .env
# Edit .env with your API keys (see Configuration section below)

# Launch with Docker
docker-compose up -d

# Access ARIA
# Frontend: http://localhost:3004
# Backend API: http://localhost:5001
# Python Agent: http://localhost:8002
```

## Configuration

### Required Environment Variables

**Backend (.env in root):**
```bash
# MongoDB
MONGODB_URI=mongodb://localhost:27019/aria?replicaSet=rs0

# JWT Secrets
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
JWT_REFRESH_SECRET=your-super-secret-refresh-key-change-this-too

# Redis
REDIS_URL=redis://localhost:6381
```

**Frontend (.env in frontend/):**
```bash
# API Endpoint
VITE_API_URL=http://localhost:5001

# Azure TTS (Optional - for natural voice synthesis)
VITE_AZURE_SPEECH_KEY=your-azure-speech-key
VITE_AZURE_SPEECH_REGION=eastus

# Voice Settings (Fallback to Web Speech API if Azure not configured)
VITE_VOICE_ENABLED=true
```

### Azure TTS Setup (Optional but Recommended)

Azure Cognitive Services Text-to-Speech provides natural, human-like voice for ARIA instead of robotic Web Speech API.

**Free Tier:** 5 million characters/month (~16,000 interactions)

**Setup Steps:**

1. **Create Azure Account:** https://azure.microsoft.com/free/
2. **Create Speech Service:**
   - Go to Azure Portal → Create Resource → Search "Speech"
   - Create new Speech Services resource
   - Choose Free (F0) pricing tier
   - Select region (e.g., `eastus`)
3. **Get Credentials:**
   - Go to your Speech resource → Keys and Endpoint
   - Copy `KEY 1` and `LOCATION/REGION`
4. **Add to .env:**
   ```bash
   VITE_AZURE_SPEECH_KEY=your-key-here
   VITE_AZURE_SPEECH_REGION=eastus
   ```

**Without Azure:** ARIA automatically falls back to browser's Web Speech API (works but sounds robotic).

**Features with Azure:**
- Natural neural voices (Jenny Neural - warm, friendly female)
- Emotional expression (cheerful, empathetic, calm)
- Audio-reactive particle visualization synced to voice
- SSML control for rate, pitch, volume

## Development Status

**Phase 0: Foundations** ✅ **COMPLETED**
- ✅ Docker Compose orchestration (MongoDB, Redis, backend, frontend, agent)
- ✅ MongoDB replica set for transactions
- ✅ Authentication system (JWT with refresh tokens)
- ✅ Tailwind CSS v4 with custom theme
- ✅ Backend integration tests (15/15 passing)

**Phase 0.75: Particle Voice Authentication** ✅ **COMPLETED**
- ✅ Particle-based login/register with voice guidance
- ✅ 5 dynamic particle formations (soundwave, field, button, loading, scattered)
- ✅ Azure TTS integration with neural voices (optional, free tier)
- ✅ Audio-reactive soundwave visualization (12-bar equalizer)
- ✅ Web Audio API frequency analysis in real-time
- ✅ Voice permission modal with localStorage persistence
- ✅ Smooth state machine with conversational prompts
- ✅ Emotion-based speech modulation (happy, calm, empathetic)

**Phase 1: Voice Command System** ✅ **COMPLETED**
- ✅ Wake-word detection ("Hi ARIA" / "Hey ARIA")
- ✅ Voice command confirmation flow (say/click yes/no/cancel)
- ✅ LLM-powered intent recognition and routing
- ✅ Action handlers (weather, navigation, settings, general)
- ✅ Echo prevention (ARIA doesn't hear herself)
- ✅ Timeout management (15-second confirmation window)
- ✅ State machine with proper cleanup and reset
- ✅ Comprehensive logging for debugging

**Phase 2: Enhanced Capabilities** 🚧 **IN PROGRESS**
- 🚧 Voice Activity Detection (VAD) for interrupts
- 🚧 Conversation transcript storage (30-day retention)
- 🚧 Dynamic AI tone variations
- 🚧 User preference learning system
- 🚧 Calendar integration (shared household events)
- 🚧 Shopping list management
- 🚧 Task tracking and reminders

See [Project Plan](docs/plans/project-plan.md) for detailed roadmap.

## License

**PolyForm Noncommercial License 1.0.0**

Copyright (c) 2025 Phillip-Juan van der Berg

- ✅ **Free for personal use, learning, and research**
- ✅ **Free for nonprofits, educational institutions, and open source projects**
- ✅ **Modify and distribute with attribution**
- ❌ **Commercial use forbidden without explicit permission**

**What is Commercial Use?**
- Using ARIA in a business or for-profit operation
- Selling access to ARIA as a service
- Integrating ARIA into commercial products
- Using ARIA to generate revenue

**Commercial Licensing:** Contact [GitHub](https://github.com/Poolchaos/ARIA) for commercial licensing options.

See [LICENSE](LICENSE) file for full legal text.

**Why This License?**
We want ARIA to be free for personal use, learning, and research while ensuring commercial users contribute back to its development. This protects the project's sustainability while keeping it accessible to individuals and nonprofits.

## Testing

ARIA includes a comprehensive testing suite for the frontend voice interface.

### Unit Tests (Vitest)
Tests logic, hooks, and components in isolation using a simulated browser environment.

```bash
cd frontend
npm test
```

### End-to-End Tests (Playwright)
Tests the full application flow in a real browser instance, injecting a "Virtual Voice" to simulate user speech.

```bash
cd frontend
npx playwright test
```

## Contributing

This project follows strict development standards. See [Core Rules](docs/_rules/core_rules.md) for:
- Code style guidelines
- Git workflow
- Testing requirements
- PR process

**We welcome contributions!** Please open an issue first to discuss major changes.
