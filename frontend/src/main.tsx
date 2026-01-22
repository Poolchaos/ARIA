// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { initParticlesEngine } from '@tsparticles/react'
import { loadSlim } from '@tsparticles/slim'
import './index.css'
import App from './App.tsx'

// Initialize tsparticles engine once
initParticlesEngine(async (engine) => {
  await loadSlim(engine);
});

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
