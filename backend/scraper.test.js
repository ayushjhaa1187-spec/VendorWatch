const axios = require('axios');
const cheerio = require('cheerio');
const Snapshot = require('./models/Snapshot');
const scrape = require('./scraper');

// Mock external dependencies
jest.mock('axios');
jest.mock('./models/Snapshot');

describe('scrape', () => {
    const mockUrl = 'https://example.com/pricing';
    const mockHtml = '<html><body><h1>Pricing</h1><p>  $10 / month  </p></body></html>';
    const expectedTextContent = 'Pricing $10 / month';

    beforeEach(() => {
        // Clear all mocks before each test
        jest.clearAllMocks();
    });

    it('should successfully scrape, extract text, and save a snapshot', async () => {
        // Setup mock implementations
        axios.get.mockResolvedValue({ data: mockHtml });

        // Mock the Snapshot constructor to return an object with a save method
        const mockSave = jest.fn().mockResolvedValue(true);
        Snapshot.mockImplementation((data) => ({
            ...data,
            save: mockSave
        }));

        const result = await scrape(mockUrl);

        // Assert axios.get was called with correct URL
        expect(axios.get).toHaveBeenCalledTimes(1);
        expect(axios.get).toHaveBeenCalledWith(mockUrl);

        // Assert Snapshot was created with correct data
        expect(Snapshot).toHaveBeenCalledTimes(1);
        expect(Snapshot).toHaveBeenCalledWith(expect.objectContaining({
            url: mockUrl,
            htmlContent: mockHtml,
            textContent: expectedTextContent,
            timestamp: expect.any(Date)
        }));

        // Assert the snapshot was saved
        expect(mockSave).toHaveBeenCalledTimes(1);

        // Assert the returned result matches
        expect(result).toMatchObject({
            url: mockUrl,
            htmlContent: mockHtml,
            textContent: expectedTextContent
        });
    });

    it('should use the default target URL if none is provided', async () => {
        axios.get.mockResolvedValue({ data: mockHtml });
        const mockSave = jest.fn().mockResolvedValue(true);
        Snapshot.mockImplementation((data) => ({
            ...data,
            save: mockSave
        }));

        await scrape();

        // The default url defined in scraper.js
        expect(axios.get).toHaveBeenCalledWith('https://render.com/pricing');
    });

    it('should handle and rethrow errors from axios.get', async () => {
        const errorMessage = 'Network error';
        axios.get.mockRejectedValue(new Error(errorMessage));

        // Use a spy on console.error to prevent it from cluttering the test output,
        // and to verify it was called.
        const consoleSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

        await expect(scrape(mockUrl)).rejects.toThrow(errorMessage);

        expect(axios.get).toHaveBeenCalledTimes(1);
        expect(Snapshot).not.toHaveBeenCalled();
        expect(consoleSpy).toHaveBeenCalledWith('Error scraping:', errorMessage);

        consoleSpy.mockRestore();
    });

    it('should handle and rethrow errors during snapshot save', async () => {
        axios.get.mockResolvedValue({ data: mockHtml });

        const errorMessage = 'Database save failed';
        const mockSave = jest.fn().mockRejectedValue(new Error(errorMessage));
        Snapshot.mockImplementation((data) => ({
            ...data,
            save: mockSave
        }));

        const consoleSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

        await expect(scrape(mockUrl)).rejects.toThrow(errorMessage);

        expect(mockSave).toHaveBeenCalledTimes(1);
        expect(consoleSpy).toHaveBeenCalledWith('Error scraping:', errorMessage);

        consoleSpy.mockRestore();
    });
});
