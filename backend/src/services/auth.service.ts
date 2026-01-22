// Copyright (c) 2025 Phillip-Juan van der Berg (https://github.com/Poolchaos/ARIA)
// Licensed under PolyForm Noncommercial License 1.0.0
// Commercial use forbidden without explicit permission from Phillip-Juan van der Berg
import { PrismaClient } from '@prisma/client';
import { hashPassword, verifyPassword } from '../utils/password';
import { generateAccessToken, generateRefreshToken, getRefreshTokenExpiry } from '../utils/jwt';
import { generateInviteCode, generateTokenId } from '../utils/crypto';

const prisma = new PrismaClient();

export interface RegisterInput {
  email: string;
  password: string;
  name: string;
  phoneticName?: string;
  inviteCode?: string;
}

export interface LoginInput {
  email: string;
  password: string;
}

export interface AuthTokens {
  accessToken: string;
  refreshToken: string;
}

export interface UserResponse {
  id: string;
  email: string;
  name: string;
  phoneticName?: string;
  role: string;
  householdId: string;
}

export async function register(input: RegisterInput) {
  const { email, password, name, phoneticName, inviteCode } = input;

  console.log('[auth.service] Register called with:', { email, name, phoneticName, inviteCode });

  // Check if user already exists
  const existingUser = await prisma.user.findUnique({ where: { email } });
  if (existingUser) {
    throw new Error('User with this email already exists');
  }

  let householdId: string | undefined;
  let role = 'member';

  // Check if joining existing household
  if (inviteCode) {
    const household = await prisma.household.findUnique({
      where: { inviteCode },
    });

    if (!household) {
      throw new Error('Invalid invite code');
    }

    householdId = household.id;
  } else {
    // Will create new household in transaction
    role = 'admin';
  }

  // Hash password
  const passwordHash = await hashPassword(password);

  // Create user and household (if needed) in a transaction
  const user = await prisma.$transaction(async (tx) => {
    let finalHouseholdId = householdId;

    // Create new household if no invite code was provided
    if (!householdId) {
      const newHousehold = await tx.household.create({
        data: {
          name: `${name}'s Household`,
          inviteCode: generateInviteCode(),
          createdById: 'temp', // Will update after user creation
        },
      });
      finalHouseholdId = newHousehold.id;
    }

    const newUser = await tx.user.create({
      data: {
        email,
        passwordHash,
        name,
        phoneticName,
        role,
        householdId: finalHouseholdId!,
      },
    });

    console.log('[auth.service] User created:', { id: newUser.id, email: newUser.email, name: newUser.name, phoneticName: newUser.phoneticName });

    // Update household createdById if new household
    if (role === 'admin' && finalHouseholdId) {
      await tx.household.update({
        where: { id: finalHouseholdId },
        data: { createdById: newUser.id },
      });
    }

    return newUser;
  });

  // Generate tokens
  const tokenId = generateTokenId();
  const accessToken = generateAccessToken(user.id, user.householdId, role);
  const refreshToken = generateRefreshToken(user.id, tokenId);

  // Store refresh token
  await prisma.refreshToken.create({
    data: {
      userId: user.id,
      token: refreshToken,
      expiresAt: getRefreshTokenExpiry(),
    },
  });

  const userResponse: UserResponse = {
    id: user.id,
    email: user.email,
    name: user.name,
    phoneticName: user.phoneticName || undefined,
    role: user.role,
    householdId: user.householdId,
  };

  console.log('[auth.service] Returning user response from register:', userResponse);

  return { user: userResponse, accessToken, refreshToken };
}

export async function login(input: LoginInput) {
  const { email, password } = input;

  // Find user
  const user = await prisma.user.findUnique({ where: { email } });
  if (!user) {
    throw new Error('Invalid email or password');
  }

  // Verify password
  const isValid = await verifyPassword(password, user.passwordHash);
  if (!isValid) {
    throw new Error('Invalid email or password');
  }

  // Generate tokens
  const tokenId = generateTokenId();
  const accessToken = generateAccessToken(user.id, user.householdId, user.role);
  const refreshToken = generateRefreshToken(user.id, tokenId);

  // Store refresh token
  await prisma.refreshToken.create({
    data: {
      userId: user.id,
      token: refreshToken,
      expiresAt: getRefreshTokenExpiry(),
    },
  });

  const userResponse: UserResponse = {
    id: user.id,
    email: user.email,
    name: user.name,
    phoneticName: user.phoneticName || undefined,
    role: user.role,
    householdId: user.householdId,
  };

  return { user: userResponse, accessToken, refreshToken };
}

export async function refreshAccessToken(refreshToken: string) {
  // Verify refresh token (will throw if invalid/expired)
  const { verifyRefreshToken } = await import('../utils/jwt');
  verifyRefreshToken(refreshToken);

  // Check if token exists in database
  const tokenRecord = await prisma.refreshToken.findUnique({
    where: { token: refreshToken },
    include: { user: true },
  });

  if (!tokenRecord) {
    throw new Error('Invalid refresh token');
  }

  // Check if token is expired
  if (tokenRecord.expiresAt < new Date()) {
    // Delete expired token
    await prisma.refreshToken.delete({ where: { token: refreshToken } });
    throw new Error('Refresh token expired');
  }

  // Generate new access token
  const user = tokenRecord.user;
  const accessToken = generateAccessToken(user.id, user.householdId, user.role);

  return { accessToken };
}

export async function logout(refreshToken: string) {
  // Delete refresh token from database
  await prisma.refreshToken.deleteMany({ where: { token: refreshToken } });
}

export async function createHousehold(name: string, creatorId: string) {
  const inviteCode = generateInviteCode();

  const household = await prisma.household.create({
    data: {
      name,
      inviteCode,
      createdById: creatorId,
    },
  });

  return {
    id: household.id,
    name: household.name,
    inviteCode: household.inviteCode,
  };
}

export async function joinHousehold(userId: string, inviteCode: string) {
  const household = await prisma.household.findUnique({
    where: { inviteCode },
  });

  if (!household) {
    throw new Error('Invalid invite code');
  }

  // Update user's household
  await prisma.user.update({
    where: { id: userId },
    data: { householdId: household.id },
  });

  return {
    id: household.id,
    name: household.name,
  };
}
