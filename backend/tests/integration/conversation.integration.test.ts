import { describe, it, expect, beforeAll, afterAll, beforeEach, vi } from 'vitest';
import request from 'supertest';
import { PrismaClient } from '@prisma/client';
import { createApp } from '../../src/app';

// Mock the Google Cloud TTS module to avoid import errors in tests
vi.mock('@google-cloud/text-to-speech', () => ({
  v1: {
    TextToSpeechClient: vi.fn().mockImplementation(() => ({
      synthesizeSpeech: vi.fn().mockResolvedValue([{ audioContent: Buffer.from('') }]),
    })),
  },
}));

const prisma = new PrismaClient();
const app = createApp();

describe('Conversation Integration Tests', () => {
  let accessToken: string;
  let userId: string;

  beforeAll(async () => {
    // Create test user (skip cleanup - MongoDB free tier issue)
    const response = await request(app)
      .post('/auth/register')
      .send({
        email: 'conversation-test@example.com',
        password: 'SecurePass123!',
        name: 'Conversation Tester',
      });

    accessToken = response.body.data.accessToken;
    userId = response.body.data.user.id;
  }, 30000); // 30 second timeout

  afterAll(async () => {
    // Skip cleanup to avoid MongoDB free tier transaction issues
    await prisma.$disconnect();
  }, 30000); // 30 second timeout

  beforeEach(async () => {
    // Skip cleanup - tests should be isolated
  });

  describe('POST /conversations', () => {
    it('should create a user message', async () => {
      const response = await request(app)
        .post('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .send({
          speaker: 'user',
          text: 'Hey ARIA, what\'s the weather?',
        })
        .expect(201);

      expect(response.body.speaker).toBe('user');
      expect(response.body.text).toBe('Hey ARIA, what\'s the weather?');
      expect(response.body.userId).toBe(userId);
      expect(response.body.expiresAt).toBeDefined();
    });

    it('should create an AI message with metadata', async () => {
      const response = await request(app)
        .post('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .send({
          speaker: 'ai',
          text: 'The weather is sunny with a high of 75°F.',
          tone: 'friendly',
          topic: 'weather',
        })
        .expect(201);

      expect(response.body.speaker).toBe('ai');
      expect(response.body.tone).toBe('friendly');
      expect(response.body.topic).toBe('weather');
    });

    it('should reject message without authentication', async () => {
      await request(app)
        .post('/conversations')
        .send({
          speaker: 'user',
          text: 'Hello',
        })
        .expect(401);
    });

    it('should reject message with invalid speaker', async () => {
      const response = await request(app)
        .post('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .send({
          speaker: 'invalid',
          text: 'Hello',
        })
        .expect(400);

      expect(response.body.error).toContain('speaker must be');
    });

    it('should reject message without text', async () => {
      await request(app)
        .post('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .send({
          speaker: 'user',
        })
        .expect(400);
    });
  });

  describe('GET /conversations', () => {
    beforeEach(async () => {
      // Create test messages
      const messages = [
        { speaker: 'user', text: 'Message 1', timestamp: new Date('2025-01-01T10:00:00Z') },
        { speaker: 'ai', text: 'Response 1', timestamp: new Date('2025-01-01T10:00:05Z') },
        { speaker: 'user', text: 'Message 2', timestamp: new Date('2025-01-02T15:00:00Z') },
        { speaker: 'ai', text: 'Response 2', timestamp: new Date('2025-01-02T15:00:05Z') },
      ];

      for (const msg of messages) {
        const expiresAt = new Date(msg.timestamp);
        expiresAt.setDate(expiresAt.getDate() + 30);

        await prisma.conversationMessage.create({
          data: {
            userId,
            speaker: msg.speaker,
            text: msg.text,
            timestamp: msg.timestamp,
            expiresAt,
          },
        });
      }
    });

    it('should retrieve conversation history', async () => {
      const response = await request(app)
        .get('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      expect(response.body.messages).toHaveLength(4);
      expect(response.body.pagination.total).toBe(4);
      expect(response.body.pagination.hasMore).toBe(false);
    });

    it('should support pagination', async () => {
      const response = await request(app)
        .get('/conversations?limit=2&offset=0')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      expect(response.body.messages).toHaveLength(2);
      expect(response.body.pagination.total).toBe(4);
      expect(response.body.pagination.hasMore).toBe(true);
    });

    it('should filter by date range', async () => {
      const response = await request(app)
        .get('/conversations?startDate=2025-01-02T00:00:00Z&endDate=2025-01-03T00:00:00Z')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      expect(response.body.messages).toHaveLength(2);
      expect(response.body.messages.every((m: any) =>
        new Date(m.timestamp) >= new Date('2025-01-02T00:00:00Z')
      )).toBe(true);
    });

    it('should return messages in descending order', async () => {
      const response = await request(app)
        .get('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      const timestamps = response.body.messages.map((m: any) => new Date(m.timestamp).getTime());
      const sorted = [...timestamps].sort((a, b) => b - a);
      expect(timestamps).toEqual(sorted);
    });

    it('should only return user\'s own messages', async () => {
      // Create another user
      const otherUser = await request(app)
        .post('/auth/register')
        .send({
          email: 'other@example.com',
          password: 'SecurePass123!',
          name: 'Other User',
        });

      // Create message for other user
      const expiresAt = new Date();
      expiresAt.setDate(expiresAt.getDate() + 30);

      await prisma.conversationMessage.create({
        data: {
          userId: otherUser.body.data.user.id,
          speaker: 'user',
          text: 'Other user message',
          expiresAt,
        },
      });

      // Request should only return current user's messages
      const response = await request(app)
        .get('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      expect(response.body.messages).toHaveLength(4);
      expect(response.body.messages.every((m: any) =>
        !m.text.includes('Other user message')
      )).toBe(true);
    });
  });

  describe('DELETE /conversations/:id', () => {
    let messageId: string;

    beforeEach(async () => {
      const expiresAt = new Date();
      expiresAt.setDate(expiresAt.getDate() + 30);

      const message = await prisma.conversationMessage.create({
        data: {
          userId,
          speaker: 'user',
          text: 'Test message',
          expiresAt,
        },
      });
      messageId = message.id;
    });

    it('should delete a message', async () => {
      await request(app)
        .delete(`/conversations/${messageId}`)
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      const deleted = await prisma.conversationMessage.findUnique({
        where: { id: messageId },
      });

      expect(deleted).toBeNull();
    });

    it('should not delete another user\'s message', async () => {
      // Create another user
      const otherUser = await request(app)
        .post('/auth/register')
        .send({
          email: 'other2@example.com',
          password: 'SecurePass123!',
          name: 'Other User 2',
        });

      // Try to delete message with wrong user's token
      await request(app)
        .delete(`/conversations/${messageId}`)
        .set('Authorization', `Bearer ${otherUser.body.data.accessToken}`)
        .expect(404);

      // Message should still exist
      const message = await prisma.conversationMessage.findUnique({
        where: { id: messageId },
      });

      expect(message).not.toBeNull();
    });

    it('should return 404 for non-existent message', async () => {
      await request(app)
        .delete('/conversations/507f1f77bcf86cd799439011')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(404);
    });
  });

  describe('DELETE /conversations', () => {
    beforeEach(async () => {
      const expiresAt = new Date();
      expiresAt.setDate(expiresAt.getDate() + 30);

      // Create multiple messages
      await prisma.conversationMessage.createMany({
        data: [
          { userId, speaker: 'user', text: 'Message 1', expiresAt },
          { userId, speaker: 'ai', text: 'Response 1', expiresAt },
          { userId, speaker: 'user', text: 'Message 2', expiresAt },
        ],
      });
    });

    it('should clear all user conversations', async () => {
      const response = await request(app)
        .delete('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      expect(response.body.success).toBe(true);

      const remaining = await prisma.conversationMessage.count({
        where: { userId },
      });

      expect(remaining).toBe(0);
    });

    it('should not delete other users\' conversations', async () => {
      // Create another user with messages
      const otherUser = await request(app)
        .post('/auth/register')
        .send({
          email: 'other3@example.com',
          password: 'SecurePass123!',
          name: 'Other User 3',
        });

      const expiresAt = new Date();
      expiresAt.setDate(expiresAt.getDate() + 30);

      await prisma.conversationMessage.create({
        data: {
          userId: otherUser.body.data.user.id,
          speaker: 'user',
          text: 'Other user message',
          expiresAt,
        },
      });

      // Clear current user's conversations
      await request(app)
        .delete('/conversations')
        .set('Authorization', `Bearer ${accessToken}`)
        .expect(200);

      // Other user's messages should remain
      const otherMessages = await prisma.conversationMessage.count({
        where: { userId: otherUser.body.data.user.id },
      });

      expect(otherMessages).toBe(1);
    });
  });
});
