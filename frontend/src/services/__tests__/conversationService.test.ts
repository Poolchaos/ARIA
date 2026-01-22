// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import axios from 'axios';
import { conversationService } from '../conversationService';

vi.mock('axios');
const mockedAxios = vi.mocked(axios);

describe('ConversationService', () => {
  const mockToken = 'mock-jwt-token';

  beforeEach(() => {
    localStorage.setItem('accessToken', mockToken);
    vi.clearAllMocks();
  });

  afterEach(() => {
    localStorage.clear();
  });

  describe('logMessage', () => {
    it('should log a user message', async () => {
      mockedAxios.post.mockResolvedValue({ data: { success: true } });

      await conversationService.logMessage('user', 'Hello ARIA');

      expect(mockedAxios.post).toHaveBeenCalledWith(
        expect.stringContaining('/conversations'),
        {
          speaker: 'user',
          text: 'Hello ARIA',
        },
        {
          headers: {
            Authorization: `Bearer ${mockToken}`,
          },
        }
      );
    });

    it('should log an AI message with metadata', async () => {
      mockedAxios.post.mockResolvedValue({ data: { success: true } });

      await conversationService.logMessage('ai', 'How can I help?', {
        tone: 'friendly',
        topic: 'greeting',
      });

      expect(mockedAxios.post).toHaveBeenCalledWith(
        expect.stringContaining('/conversations'),
        {
          speaker: 'ai',
          text: 'How can I help?',
          tone: 'friendly',
          topic: 'greeting',
        },
        expect.any(Object)
      );
    });

    it('should not throw on API error', async () => {
      mockedAxios.post.mockRejectedValue(new Error('Network error'));

      // Should not throw
      await expect(
        conversationService.logMessage('user', 'Test')
      ).resolves.toBeUndefined();
    });

    it('should handle interrupted messages', async () => {
      mockedAxios.post.mockResolvedValue({ data: { success: true } });

      await conversationService.logMessage('ai', 'I was saying...', {
        interrupted: true,
      });

      expect(mockedAxios.post).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          interrupted: true,
        }),
        expect.any(Object)
      );
    });
  });

  describe('getHistory', () => {
    it('should fetch conversation history with default params', async () => {
      const mockResponse = {
        messages: [
          {
            id: '1',
            speaker: 'user',
            text: 'Hello',
            timestamp: new Date(),
          },
        ],
        pagination: {
          total: 1,
          limit: 50,
          offset: 0,
          hasMore: false,
        },
      };

      mockedAxios.get.mockResolvedValue({ data: mockResponse });

      const result = await conversationService.getHistory();

      expect(mockedAxios.get).toHaveBeenCalledWith(
        expect.stringContaining('/conversations'),
        expect.objectContaining({
          headers: {
            Authorization: `Bearer ${mockToken}`,
          },
        })
      );

      expect(result).toEqual(mockResponse);
    });

    it('should support pagination params', async () => {
      const mockResponse = {
        messages: [],
        pagination: {
          total: 100,
          limit: 10,
          offset: 20,
          hasMore: true,
        },
      };

      mockedAxios.get.mockResolvedValue({ data: mockResponse });

      await conversationService.getHistory({
        limit: 10,
        offset: 20,
      });

      expect(mockedAxios.get).toHaveBeenCalledWith(
        expect.stringContaining('limit=10'),
        expect.any(Object)
      );

      expect(mockedAxios.get).toHaveBeenCalledWith(
        expect.stringContaining('offset=20'),
        expect.any(Object)
      );
    });

    it('should support date range filtering', async () => {
      const startDate = new Date('2025-01-01');
      const endDate = new Date('2025-01-31');

      const mockResponse = {
        messages: [],
        pagination: { total: 0, limit: 50, offset: 0, hasMore: false },
      };

      mockedAxios.get.mockResolvedValue({ data: mockResponse });

      await conversationService.getHistory({
        startDate,
        endDate,
      });

      const call = mockedAxios.get.mock.calls[0][0];
      expect(call).toContain('startDate=');
      expect(call).toContain('endDate=');
    });
  });

  describe('deleteMessage', () => {
    it('should delete a specific message', async () => {
      const messageId = 'test-message-id';
      mockedAxios.delete.mockResolvedValue({ data: { success: true } });

      await conversationService.deleteMessage(messageId);

      expect(mockedAxios.delete).toHaveBeenCalledWith(
        expect.stringContaining(`/conversations/${messageId}`),
        {
          headers: {
            Authorization: `Bearer ${mockToken}`,
          },
        }
      );
    });

    it('should propagate API errors', async () => {
      mockedAxios.delete.mockRejectedValue(new Error('Not found'));

      await expect(
        conversationService.deleteMessage('invalid-id')
      ).rejects.toThrow('Not found');
    });
  });

  describe('clearAll', () => {
    it('should clear all conversations', async () => {
      mockedAxios.delete.mockResolvedValue({ data: { success: true } });

      await conversationService.clearAll();

      expect(mockedAxios.delete).toHaveBeenCalledWith(
        expect.stringContaining('/conversations'),
        {
          headers: {
            Authorization: `Bearer ${mockToken}`,
          },
        }
      );
    });

    it('should use correct endpoint', async () => {
      mockedAxios.delete.mockResolvedValue({ data: { success: true } });

      await conversationService.clearAll();

      const call = mockedAxios.delete.mock.calls[0][0];
      // Should not include an ID in the path
      expect(call).not.toMatch(/\/conversations\/[a-z0-9]+/);
      expect(call).toMatch(/\/conversations$/);
    });
  });
});
