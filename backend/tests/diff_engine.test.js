const generateDiff = require('../diff_engine');
const Snapshot = require('../models/Snapshot');

jest.mock('../models/Snapshot');
jest.mock('../models/Diff');

describe('generateDiff', () => {
    afterEach(() => {
        jest.clearAllMocks();
    });

    it('should return null if less than 2 snapshots exist', async () => {
        // Mock find().sort().limit() chain
        const mockLimit = jest.fn().mockResolvedValue([{ url: 'https://test.com', textContent: 'test' }]);
        const mockSort = jest.fn().mockReturnValue({ limit: mockLimit });
        Snapshot.find.mockReturnValue({ sort: mockSort });

        const result = await generateDiff('https://test.com');

        expect(result).toBeNull();
        expect(Snapshot.find).toHaveBeenCalledWith({ url: 'https://test.com' });
    });
});
