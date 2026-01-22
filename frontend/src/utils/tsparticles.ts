// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import type { Engine } from '@tsparticles/engine';
import { loadSlim } from '@tsparticles/slim';
import { loadPolygonMaskPlugin } from '@tsparticles/plugin-polygon-mask';

let initialized = false;

export async function initParticles(engine: Engine): Promise<void> {
  if (initialized) return;

  await loadSlim(engine);
  await loadPolygonMaskPlugin(engine);
  initialized = true;
}