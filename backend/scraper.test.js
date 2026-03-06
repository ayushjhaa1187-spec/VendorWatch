const axios = require('axios');
const mongoose = require('mongoose');
const scrape = require('./scraper');
const Snapshot = require('./models/Snapshot');

// Mock axios
jest.mock('axios');

describe('scraper', () => {
    let saveMock;
    let consoleLogSpy;
    let consoleErrorSpy;

    beforeEach(() => {
        // Reset all mocks before each test
        jest.clearAllMocks();

        // Silence console output during tests
        consoleLogSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
        consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

        // Mock the Snapshot model's save method
        saveMock = jest.fn().mockResolvedValue({
            url: 'https://example.com',
            htmlContent: '<html><body><p>Hello   World</p></body></html>',
            textContent: 'Hello World',
            timestamp: new Date()
        });

        jest.spyOn(Snapshot.prototype, 'save').mockImplementation(saveMock);
    });

    afterEach(() => {
        jest.restoreAllMocks();
    });

    it('should successfully scrape a website, parse HTML, and save a snapshot', async () => {
        const mockHtml = '<html><body><div><h1>Test</h1><p>  Some content \n with  spaces   </p></div></body></html>';
        const targetUrl = 'https://example.com/test';

        axios.get.mockResolvedValue({ data: mockHtml });

        const snapshot = await scrape(targetUrl);

        expect(axios.get).toHaveBeenCalledWith(targetUrl);
        expect(axios.get).toHaveBeenCalledTimes(1);

        expect(saveMock).toHaveBeenCalled();
        expect(saveMock).toHaveBeenCalledTimes(1);

        // Verify the extracted text context is trimmed and extra whitespace is removed
        expect(snapshot.url).toBe(targetUrl);
        expect(snapshot.htmlContent).toBe(mockHtml);
        expect(snapshot.textContent).toBe('Test Some content with spaces');
        expect(snapshot.timestamp).toBeInstanceOf(Date);

        expect(consoleLogSpy).toHaveBeenCalledWith(`Fetching ${targetUrl}...`);
        expect(consoleLogSpy).toHaveBeenCalledWith(expect.stringContaining(`Snapshot saved for ${targetUrl} at`));
    });

    it('should use the default target URL if none is provided', async () => {
        const mockHtml = '<html><body><p>Default Content</p></body></html>';
        axios.get.mockResolvedValue({ data: mockHtml });

        const snapshot = await scrape();

        const defaultUrl = 'https://render.com/pricing';
        expect(axios.get).toHaveBeenCalledWith(defaultUrl);
        expect(snapshot.url).toBe(defaultUrl);
        expect(snapshot.textContent).toBe('Default Content');
    });

    it('should throw an error and log it if the HTTP request fails', async () => {
        const mockError = new Error('Network Error');
        axios.get.mockRejectedValue(mockError);

        await expect(scrape('https://example.com/error')).rejects.toThrow('Network Error');

        expect(consoleErrorSpy).toHaveBeenCalledWith('Error scraping:', 'Network Error');
        expect(saveMock).not.toHaveBeenCalled();
    });

    it('should handle empty HTML gracefully', async () => {
        axios.get.mockResolvedValue({ data: '' });

        const snapshot = await scrape('https://example.com/empty');

        expect(snapshot.textContent).toBe('');
        expect(saveMock).toHaveBeenCalledTimes(1);
    });
});
