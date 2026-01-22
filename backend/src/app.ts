// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import express, { Express, Request, Response } from 'express';
import cors from 'cors';
import authRoutes from './routes/auth.routes';
import ttsRoutes from './routes/tts.routes';
import userRoutes from './routes/user.routes';
import conversationRoutes from './routes/conversation.routes';

export const createApp = (): Express => {
  const app = express();

  // Middleware
  app.use(cors({
    origin: [
      process.env.FRONTEND_URL || 'http://localhost:3004',
      'http://localhost:5173',
      'http://localhost:3004'
    ],
    credentials: true,
  }));

  app.use(express.json());
  app.use(express.urlencoded({ extended: true }));

  // Request logging
  app.use((req, _res, next) => {
    console.log(`${new Date().toISOString()} - ${req.method} ${req.path}`);
    next();
  });

  // Health check
  app.get('/health', (_req: Request, res: Response) => {
    res.status(200).json({
      success: true,
      status: 'healthy',
      timestamp: new Date().toISOString(),
    });
  });

  // API routes
  app.use('/auth', authRoutes);
  app.use('/tts', ttsRoutes);
  app.use('/user', userRoutes);
  app.use('/conversations', conversationRoutes);

  // 404 handler
  app.use((_req: Request, res: Response) => {
    res.status(404).json({
      success: false,
      error: 'Route not found',
    });
  });

  // Global error handler
  app.use((err: Error, _req: Request, res: Response) => {
    console.error('Unhandled error:', err);
    res.status(500).json({
      success: false,
      error: 'Internal server error',
    });
  });

  return app;
};

// Export default app instance for testing
export const app = createApp();
