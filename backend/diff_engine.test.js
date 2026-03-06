const generateDiff = require('./diff_engine');
const Snapshot = require('./models/Snapshot');

// Mock the models
jest.mock('./models/Snapshot');
jest.mock('./models/Diff');

describe('generateDiff Error Handling', () => {
    let consoleErrorSpy;

    beforeEach(() => {
        // Clear mocks before each test
        jest.clearAllMocks();
        // Spy on console.error to avoid printing to the test output and to assert on it
        consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});
        // Mock console.log just to keep output clean
        jest.spyOn(console, 'log').mockImplementation(() => {});
    });

    afterEach(() => {
        // Restore console methods
        consoleErrorSpy.mockRestore();
        jest.restoreAllMocks();
    });

    it('should log and re-throw errors from Snapshot.find', async () => {
        // Arrange
        const mockError = new Error('Database connection failed');
        // Setup the mock chain: Snapshot.find().sort().limit()
        const mockLimit = jest.fn().mockRejectedValue(mockError);
        const mockSort = jest.fn().mockReturnValue({ limit: mockLimit });
        Snapshot.find.mockReturnValue({ sort: mockSort });

        // Act & Assert
        await expect(generateDiff('https://example.com')).rejects.toThrow(mockError);

        // Verify console.error was called with the correct message
        expect(consoleErrorSpy).toHaveBeenCalledWith('Error in diff engine:', mockError.message);
    });
});
