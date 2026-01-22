import { PrismaClient } from '@prisma/client';

/**
 * Clean database without using transactions.
 * MongoDB free tier (M0) doesn't support transactions,
 * so we clean collections individually.
 */
export async function cleanDatabase(prisma: PrismaClient) {
  try {
    // Delete in reverse dependency order
    await prisma.conversationMessage.deleteMany({}).catch(() => {});
    await prisma.refreshToken.deleteMany({}).catch(() => {});
    await prisma.calendarEvent.deleteMany({}).catch(() => {});
    await prisma.shoppingList.deleteMany({}).catch(() => {});
    await prisma.expense.deleteMany({}).catch(() => {});
    await prisma.budget.deleteMany({}).catch(() => {});
    await prisma.user.deleteMany({}).catch(() => {});
    await prisma.household.deleteMany({}).catch(() => {});
  } catch (error) {
    console.error('Error cleaning database:', error);
  }
}
