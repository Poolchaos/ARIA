# Backend Testing

## Test Suites

- **Unit Tests**: `tests/*.test.ts` - Test individual services and utilities
- **Integration Tests**: `tests/integration/*.integration.test.ts` - Test API endpoints with database

## MongoDB Requirements

**Important**: Integration tests require MongoDB with transaction support.

MongoDB Atlas free tier (M0) does **NOT** support transactions. To run integration tests, you need:

1. **Local MongoDB Replica Set** (recommended for testing)
   ```powershell
   # Install MongoDB locally
   # Then start as replica set:
   mongod --replSet rs0 --dbpath ./data
   ```

2. **MongoDB Atlas M10+ Tier** (paid, supports transactions)

## Running Tests

```powershell
# All tests
npm test

# Unit tests only (no database transactions required)
npm test -- tests/*.test.ts

# Integration tests (requires MongoDB with transactions)
npm test -- tests/integration/*.integration.test.ts
```

## Test Database

Integration tests use the `DATABASE_URL` from `.env`. Make sure it points to a test database, **NOT your production database**.

Tests will:
- Clean all collections before/after running
- Create test data
- Clean up after themselves

## Troubleshooting

### Error: "Transactions are not supported by this deployment"

You're using MongoDB Atlas M0 (free tier). Options:
1. Use a local MongoDB replica set
2. Upgrade to Atlas M10+ tier
3. Skip integration tests and rely on unit tests

### Tests Timeout

Increase timeout in `vitest.config.ts`:
```typescript
test: {
  hookTimeout: 30000, // 30 seconds
  testTimeout: 10000  // 10 seconds
}
```
