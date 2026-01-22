/**
 * Copyright (c) 2025 Dillon Baird
 *
 * This file is part of ARIA, licensed under the PolyForm Noncommercial License 1.0.0.
 * For personal, academic, or non-profit use only.
 * Commercial use requires a separate license: https://polyformproject.org/licenses/noncommercial/1.0.0
 */

import { MongoMemoryReplSet } from 'mongodb-memory-server';
import { PrismaClient } from '@prisma/client';

let mongoServer: MongoMemoryReplSet;
let prisma: PrismaClient;

export async function setupTestDatabase() {
  console.log('Starting MongoDB Memory Server...');
  mongoServer = await MongoMemoryReplSet.create({
    replSet: {
      count: 1,
      storageEngine: 'wiredTiger',
      dbName: 'aria-test',
    },
    instanceOpts: [{
      port: undefined, // Random port
    }],
  });
  console.log('MongoDB Memory Server started');
  // Get the base URI and insert the database name before query parameters
  const baseUri = mongoServer.getUri();
  // Insert database name between host:port and query string
  // baseUri format is like "mongodb://host:port/?params"
  const uri = baseUri.replace('/?', '/aria-test?');
  console.log('MongoDB URI:', uri);

  // Set the database URL for Prisma
  process.env.DATABASE_URL = uri;

  // Create Prisma client
  prisma = new PrismaClient({
    datasources: {
      db: {
        url: uri,
      },
    },
  });

  await prisma.$connect();

  return { mongoServer, prisma };
}

export async function teardownTestDatabase() {
  if (prisma) {
    await prisma.$disconnect();
  }
  if (mongoServer) {
    await mongoServer.stop();
  }
}

export function getTestPrisma() {
  return prisma;
}
