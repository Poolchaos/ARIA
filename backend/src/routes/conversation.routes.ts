// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import { Router } from 'express';
import { PrismaClient, Prisma } from '@prisma/client';
import { authenticateToken } from '../middleware/auth';

const router = Router();
const prisma = new PrismaClient();

// Get user's conversation history
router.get('/', authenticateToken, async (req, res) => {
  try {
    const userId = req.user?.userId;
    const { limit = 50, offset = 0, startDate, endDate } = req.query;

    const where: Prisma.ConversationMessageWhereInput = { userId };

    // Optional date filtering
    if (startDate || endDate) {
      where.timestamp = {};
      if (startDate) where.timestamp.gte = new Date(startDate as string);
      if (endDate) where.timestamp.lte = new Date(endDate as string);
    }

    const messages = await prisma.conversationMessage.findMany({
      where,
      orderBy: { timestamp: 'desc' },
      take: Number(limit),
      skip: Number(offset),
      select: {
        id: true,
        speaker: true,
        text: true,
        tone: true,
        topic: true,
        interrupted: true,
        timestamp: true,
      },
    });

    const total = await prisma.conversationMessage.count({ where });

    res.json({
      messages,
      pagination: {
        total,
        limit: Number(limit),
        offset: Number(offset),
        hasMore: total > Number(offset) + Number(limit),
      },
    });
  } catch (error) {
    console.error('Error fetching conversations:', error);
    res.status(500).json({ error: 'Failed to fetch conversation history' });
  }
});

// Create a new conversation message
router.post('/', authenticateToken, async (req, res) => {
  try {
    const userId = req.user?.userId;

    if (!userId) {
      return res.status(401).json({ error: 'Unauthorized' });
    }

    const { speaker, text, tone, topic, interrupted } = req.body;

    if (!speaker || !text) {
      return res.status(400).json({ error: 'speaker and text are required' });
    }

    if (speaker !== 'user' && speaker !== 'ai') {
      return res.status(400).json({ error: 'speaker must be "user" or "ai"' });
    }

    // Calculate expiration date (30 days from now)
    const expiresAt = new Date();
    expiresAt.setDate(expiresAt.getDate() + 30);

    const message = await prisma.conversationMessage.create({
      data: {
        userId,
        speaker,
        text,
        tone: tone || null,
        topic: topic || null,
        interrupted: interrupted || false,
        expiresAt,
      },
    });

    res.status(201).json(message);
  } catch (error) {
    console.error('Error creating conversation message:', error);
    res.status(500).json({ error: 'Failed to save conversation message' });
  }
});

// Delete specific conversation message
router.delete('/:id', authenticateToken, async (req, res) => {
  try {
    const userId = req.user?.userId;
    const { id } = req.params;

    // Verify ownership
    const message = await prisma.conversationMessage.findUnique({
      where: { id },
    });

    if (!message || message.userId !== userId) {
      return res.status(404).json({ error: 'Message not found' });
    }

    await prisma.conversationMessage.delete({ where: { id } });

    res.json({ success: true });
  } catch (error) {
    console.error('Error deleting conversation message:', error);
    res.status(500).json({ error: 'Failed to delete message' });
  }
});

// Clear all conversation history for user
router.delete('/', authenticateToken, async (req, res) => {
  try {
    const userId = req.user?.userId;

    await prisma.conversationMessage.deleteMany({
      where: { userId },
    });

    res.json({ success: true, message: 'All conversations cleared' });
  } catch (error) {
    console.error('Error clearing conversations:', error);
    res.status(500).json({ error: 'Failed to clear conversation history' });
  }
});

export default router;
