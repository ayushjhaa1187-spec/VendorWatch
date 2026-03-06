const request = require('supertest');
const mongoose = require('mongoose');

// Mock mongoose before requiring server
jest.mock('mongoose', () => {
    const actualMongoose = jest.requireActual('mongoose');
    return {
        ...actualMongoose,
        connect: jest.fn().mockResolvedValue(),
        disconnect: jest.fn().mockResolvedValue(),
    };
});

const app = require('../server');
const Diff = require('../models/Diff');
const Snapshot = require('../models/Snapshot');

// Mock the models
jest.mock('../models/Diff');
jest.mock('../models/Snapshot');

describe('API Endpoints', () => {
  afterEach(() => {
      jest.clearAllMocks();
  });

  describe('GET /api/diffs', () => {
    it('should return diffs from database', async () => {
        const mockDiffs = [
            { _id: '1', url: 'http://test1.com', timestamp: new Date() },
            { _id: '2', url: 'http://test2.com', timestamp: new Date() }
        ];

        const mockSort = jest.fn().mockReturnThis();
        const mockLimit = jest.fn().mockResolvedValue(mockDiffs);

        Diff.find.mockReturnValue({
            sort: mockSort,
            limit: mockLimit
        });

        const response = await request(app).get('/api/diffs');

        expect(response.status).toBe(200);
        expect(response.body.length).toBe(2);
        // Date objects are serialized to strings in JSON response
        expect(response.body[0].url).toBe('http://test1.com');

        expect(Diff.find).toHaveBeenCalledTimes(1);
        expect(mockSort).toHaveBeenCalledWith({ timestamp: -1 });
        expect(mockLimit).toHaveBeenCalledWith(20);
    });

    it('should handle database errors', async () => {
        const mockSort = jest.fn().mockReturnThis();
        const mockLimit = jest.fn().mockRejectedValue(new Error('Mock DB Error'));

        Diff.find.mockReturnValue({
            sort: mockSort,
            limit: mockLimit
        });

        const response = await request(app).get('/api/diffs');

        expect(response.status).toBe(500);
        expect(response.body).toEqual({ error: 'Mock DB Error' });
    });
  });

  describe('GET /api/snapshots', () => {
      it('should return snapshots from database', async () => {
          const mockSnapshots = [
              { _id: '1', url: 'http://test1.com', timestamp: new Date() },
              { _id: '2', url: 'http://test2.com', timestamp: new Date() }
          ];

          const mockSort = jest.fn().mockReturnThis();
          const mockSelect = jest.fn().mockResolvedValue(mockSnapshots);

          Snapshot.find.mockReturnValue({
              sort: mockSort,
              select: mockSelect
          });

          const response = await request(app).get('/api/snapshots');

          expect(response.status).toBe(200);
          expect(response.body.length).toBe(2);
          expect(response.body[0].url).toBe('http://test1.com');

          expect(Snapshot.find).toHaveBeenCalledTimes(1);
          expect(mockSort).toHaveBeenCalledWith({ timestamp: -1 });
          expect(mockSelect).toHaveBeenCalledWith('url timestamp _id');
      });

      it('should handle database errors', async () => {
          const mockSort = jest.fn().mockReturnThis();
          const mockSelect = jest.fn().mockRejectedValue(new Error('Mock DB Error'));

          Snapshot.find.mockReturnValue({
              sort: mockSort,
              select: mockSelect
          });

          const response = await request(app).get('/api/snapshots');

          expect(response.status).toBe(500);
          expect(response.body).toEqual({ error: 'Mock DB Error' });
      });
  });

  describe('GET /', () => {
      it('should return health check message', async () => {
          const response = await request(app).get('/');
          expect(response.status).toBe(200);
          expect(response.text).toBe('Category Intelligence API is running');
      });
  });
});
