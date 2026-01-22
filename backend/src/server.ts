// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import { createApp } from './app';

const PORT = process.env.PORT || 5000;

const app = createApp();

app.listen(PORT, () => {
  console.log(`🚀 ARIA Backend server running on port ${PORT}`);
  console.log(`📍 Health check: http://localhost:${PORT}/health`);
  console.log(`🔐 Auth API: http://localhost:${PORT}/auth`);
  console.log(`🌍 Environment: ${process.env.NODE_ENV || 'development'}`);
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('SIGTERM received, shutting down gracefully...');
  process.exit(0);
});

process.on('SIGINT', () => {
  console.log('SIGINT received, shutting down gracefully...');
  process.exit(0);
});
