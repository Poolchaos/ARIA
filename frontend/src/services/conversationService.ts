// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5001';

export interface ConversationMessage {
  id: string;
  speaker: 'user' | 'ai';
  text: string;
  tone?: string;
  topic?: string;
  interrupted?: boolean;
  timestamp: Date;
}

export interface ConversationResponse {
  messages: ConversationMessage[];
  pagination: {
    total: number;
    limit: number;
    offset: number;
    hasMore: boolean;
  };
}

class ConversationService {
  private getAuthHeaders() {
    const token = localStorage.getItem('accessToken');
    return {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    };
  }

  async logMessage(
    speaker: 'user' | 'ai',
    text: string,
    options?: {
      tone?: string;
      topic?: string;
      interrupted?: boolean;
    }
  ): Promise<void> {
    try {
      await axios.post(
        `${API_URL}/conversations`,
        {
          speaker,
          text,
          ...options,
        },
        this.getAuthHeaders()
      );
    } catch (error) {
      console.error('Failed to log conversation message:', error);
      // Don't throw - logging shouldn't break the app
    }
  }

  async getHistory(options?: {
    limit?: number;
    offset?: number;
    startDate?: Date;
    endDate?: Date;
  }): Promise<ConversationResponse> {
    const params = new URLSearchParams();
    if (options?.limit) params.append('limit', options.limit.toString());
    if (options?.offset) params.append('offset', options.offset.toString());
    if (options?.startDate) params.append('startDate', options.startDate.toISOString());
    if (options?.endDate) params.append('endDate', options.endDate.toISOString());

    const { data } = await axios.get<ConversationResponse>(
      `${API_URL}/conversations?${params.toString()}`,
      this.getAuthHeaders()
    );

    return data;
  }

  async deleteMessage(id: string): Promise<void> {
    await axios.delete(
      `${API_URL}/conversations/${id}`,
      this.getAuthHeaders()
    );
  }

  async clearAll(): Promise<void> {
    await axios.delete(
      `${API_URL}/conversations`,
      this.getAuthHeaders()
    );
  }
}

export const conversationService = new ConversationService();
