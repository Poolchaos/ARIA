/**
 * Copyright (c) 2025 Dillon Baird
 *
 * This file is part of ARIA, licensed under the PolyForm Noncommercial License 1.0.0.
 * For personal, academic, or non-profit use only.
 * Commercial use requires a separate license: https://polyformproject.org/licenses/noncommercial/1.0.0
 */

import { setupTestDatabase, teardownTestDatabase } from './helpers/mongodb';

export async function setup() {
  await setupTestDatabase();
}

export async function teardown() {
  await teardownTestDatabase();
}
