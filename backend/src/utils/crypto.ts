// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import crypto from 'crypto';

export function generateInviteCode(): string {
  // Generate 8-character alphanumeric code (uppercase for readability)
  return crypto.randomBytes(4).toString('hex').toUpperCase();
}

export function generateTokenId(): string {
  return crypto.randomBytes(16).toString('hex');
}
