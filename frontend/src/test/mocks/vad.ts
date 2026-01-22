// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import { vi } from 'vitest';

export const MockMicVAD = {
  new: vi.fn().mockResolvedValue({
    start: vi.fn(),
    pause: vi.fn(),
    destroy: vi.fn(),
  }),
};
