// Set timeout early
jest.setTimeout(30000);

const request = require('supertest');
const mongoose = require('mongoose');
const { MongoMemoryServer } = require('mongodb-memory-server');

// Mock out the mongoose connect in the server module before requiring it
jest.mock('mongoose', () => {
    const originalMongoose = jest.requireActual('mongoose');
    return {
        ...originalMongoose,
        connect: jest.fn().mockResolvedValue(),
    };
});

const app = require('../server');
const Snapshot = require('../models/Snapshot');
const Diff = require('../models/Diff');

let mongoServer;

beforeAll(async () => {
  mongoServer = await MongoMemoryServer.create();
  const mongoUri = mongoServer.getUri();

  // Actually connect the original mongoose to the memory server
  const originalMongoose = jest.requireActual('mongoose');
  if (originalMongoose.connection.readyState !== 0) {
      await originalMongoose.disconnect();
  }

  await originalMongoose.connect(mongoUri);
});

afterAll(async () => {
  const originalMongoose = jest.requireActual('mongoose');
  if (originalMongoose.connection.readyState !== 0) {
      await originalMongoose.disconnect();
  }
  if (mongoServer) {
      await mongoServer.stop();
  }
});

afterEach(async () => {
  const originalMongoose = jest.requireActual('mongoose');
  if (originalMongoose.connection.readyState !== 0) {
      await Snapshot.deleteMany({});
      await Diff.deleteMany({});
  }
});

describe('API Endpoints', () => {
  describe('GET /api/snapshots', () => {
    it('should return 200 and a list of snapshots', async () => {
      // Create test data
      const snapshotData = [
        { url: 'https://example.com/1', htmlContent: '<html>test1</html>' },
        { url: 'https://example.com/2', htmlContent: '<html>test2</html>' }
      ];
      await Snapshot.insertMany(snapshotData);

      const response = await request(app).get('/api/snapshots');

      expect(response.status).toBe(200);
      expect(Array.isArray(response.body)).toBe(true);
      expect(response.body.length).toBe(2);

      // The API returns them sorted by timestamp descending, so the second one should be first
      expect(response.body[0]).toHaveProperty('_id');
      expect(response.body[0]).toHaveProperty('url');
      expect(response.body[0]).toHaveProperty('timestamp');
      expect(response.body[0]).not.toHaveProperty('htmlContent');
      expect(response.body[0]).not.toHaveProperty('textContent');
    });

    it('should return 500 if an error occurs', async () => {
      // Mock Snapshot.find to throw an error
      jest.spyOn(Snapshot, 'find').mockImplementationOnce(() => {
        throw new Error('Database error');
      });

      const response = await request(app).get('/api/snapshots');

      expect(response.status).toBe(500);
      expect(response.body).toHaveProperty('error');
      expect(response.body.error).toBe('Database error');

      // Restore the mock
      Snapshot.find.mockRestore();
    });
  });
});
