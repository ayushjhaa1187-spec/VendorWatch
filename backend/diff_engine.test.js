const generateDiff = require('./diff_engine');
const Snapshot = require('./models/Snapshot');
const Diff = require('./models/Diff');
const diff = require('diff');

jest.mock('./models/Snapshot');
jest.mock('./models/Diff');
jest.mock('diff');

describe('generateDiff', () => {
    beforeEach(() => {
        jest.clearAllMocks();
    });

    it('should return null if there are less than 2 snapshots', async () => {
        const mockSnapshots = [{ url: 'http://test.com', timestamp: new Date() }];

        Snapshot.find.mockReturnValue({
            sort: jest.fn().mockReturnThis(),
            limit: jest.fn().mockResolvedValue(mockSnapshots)
        });

        const result = await generateDiff('http://test.com');
        expect(result).toBeNull();
    });

    it('should return null if snapshots is empty', async () => {
        Snapshot.find.mockReturnValue({
            sort: jest.fn().mockReturnThis(),
            limit: jest.fn().mockResolvedValue([])
        });

        const result = await generateDiff('http://test.com');
        expect(result).toBeNull();
    });

    it('should save and return a diff record if there are changes', async () => {
        const mockSnapshots = [
            { url: 'http://test.com', timestamp: new Date(), textContent: 'new content' },
            { url: 'http://test.com', timestamp: new Date(), textContent: 'old content' }
        ];

        Snapshot.find.mockReturnValue({
            sort: jest.fn().mockReturnThis(),
            limit: jest.fn().mockResolvedValue(mockSnapshots)
        });

        diff.diffWords.mockReturnValue([
            { value: 'new ', added: true, removed: undefined },
            { value: 'content' },
            { value: 'old ', added: undefined, removed: true }
        ]);

        const mockSave = jest.fn().mockResolvedValue(true);
        const diffMock = jest.fn().mockImplementation((data) => ({
            ...data,
            save: mockSave
        }));
        Diff.mockImplementation(diffMock);

        const result = await generateDiff('http://test.com');

        expect(diff.diffWords).toHaveBeenCalledWith('old content', 'new content');
        expect(Diff).toHaveBeenCalledWith(expect.objectContaining({
            url: 'http://test.com',
            summary: 'Detected 1 additions and 1 removals.',
            changes: [
                { value: 'new ', added: true, removed: undefined, count: undefined },
                { value: 'old ', added: undefined, removed: true, count: undefined }
            ]
        }));
        expect(mockSave).toHaveBeenCalled();
        expect(result).not.toBeNull();
        expect(result.summary).toBe('Detected 1 additions and 1 removals.');
    });

    it('should return null if there are no significant changes', async () => {
        const mockSnapshots = [
            { url: 'http://test.com', timestamp: new Date(), textContent: 'same content' },
            { url: 'http://test.com', timestamp: new Date(), textContent: 'same content' }
        ];

        Snapshot.find.mockReturnValue({
            sort: jest.fn().mockReturnThis(),
            limit: jest.fn().mockResolvedValue(mockSnapshots)
        });

        diff.diffWords.mockReturnValue([
            { value: 'same content' } // No added or removed
        ]);

        const result = await generateDiff('http://test.com');

        expect(diff.diffWords).toHaveBeenCalledWith('same content', 'same content');
        expect(Diff).not.toHaveBeenCalled();
        expect(result).toBeNull();
    });

    it('should handle errors thrown during execution', async () => {
        const mockError = new Error('Database error');
        Snapshot.find.mockReturnValue({
            sort: jest.fn().mockReturnThis(),
            limit: jest.fn().mockRejectedValue(mockError)
        });

        await expect(generateDiff('http://test.com')).rejects.toThrow('Database error');
    });

    it('should use DEFAULT_TARGET_URL if no URL is provided', async () => {
        const mockSnapshots = [
            { url: 'https://render.com/pricing', timestamp: new Date(), textContent: 'new' },
            { url: 'https://render.com/pricing', timestamp: new Date(), textContent: 'old' }
        ];

        const mockFind = jest.fn().mockReturnValue({
            sort: jest.fn().mockReturnThis(),
            limit: jest.fn().mockResolvedValue(mockSnapshots)
        });
        Snapshot.find.mockImplementation(mockFind);

        diff.diffWords.mockReturnValue([
            { value: 'new', added: true }
        ]);

        const mockSave = jest.fn().mockResolvedValue(true);
        Diff.mockImplementation((data) => ({
            ...data,
            save: mockSave
        }));

        await generateDiff();

        expect(mockFind).toHaveBeenCalledWith({ url: 'https://render.com/pricing' });
    });
});
