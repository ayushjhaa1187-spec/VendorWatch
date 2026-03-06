const request = require('supertest');
const mongoose = require('mongoose');

// Mock mongoose connect before requiring app
jest.mock('mongoose', () => {
    const originalMongoose = jest.requireActual('mongoose');
    return {
        ...originalMongoose,
        connect: jest.fn().mockResolvedValue('Connected'),
        connection: {
            close: jest.fn().mockResolvedValue('Closed')
        }
    };
});

const app = require('./server');
const Snapshot = require('./models/Snapshot');

// Mock Mongoose's find method
jest.mock('./models/Snapshot');

describe('GET /api/snapshots', () => {
    afterEach(() => {
        jest.clearAllMocks();
    });

    it('should return 200 and a list of snapshots', async () => {
        const mockSnapshots = [
            { _id: '1', url: 'http://example.com/1', timestamp: new Date('2023-01-01') },
            { _id: '2', url: 'http://example.com/2', timestamp: new Date('2023-01-02') }
        ];

        // Setup the mock chain for Snapshot.find().sort().select()
        const mockSelect = jest.fn().mockResolvedValue(mockSnapshots);
        const mockSort = jest.fn().mockReturnValue({ select: mockSelect });
        Snapshot.find.mockReturnValue({ sort: mockSort });

        const res = await request(app).get('/api/snapshots');

        expect(res.statusCode).toBe(200);
        expect(res.body).toEqual(JSON.parse(JSON.stringify(mockSnapshots)));

        expect(Snapshot.find).toHaveBeenCalledTimes(1);
        expect(mockSort).toHaveBeenCalledWith({ timestamp: -1 });
        expect(mockSelect).toHaveBeenCalledWith('url timestamp _id');
    });

    it('should return 500 when database error occurs', async () => {
        const errorMessage = 'Database connection failed';

        // Setup the mock to throw an error
        const mockSelect = jest.fn().mockRejectedValue(new Error(errorMessage));
        const mockSort = jest.fn().mockReturnValue({ select: mockSelect });
        Snapshot.find.mockReturnValue({ sort: mockSort });

        const res = await request(app).get('/api/snapshots');

        expect(res.statusCode).toBe(500);
        expect(res.body).toEqual({ error: errorMessage });
    });
});
