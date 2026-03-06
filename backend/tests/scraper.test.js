const axios = require('axios');
const scrape = require('../scraper');
const Snapshot = require('../models/Snapshot');
const mongoose = require('mongoose');

// Mock axios and Snapshot model to prevent actual network/DB requests during tests
jest.mock('axios');
jest.mock('../models/Snapshot');

describe('Scraper', () => {
    describe('Error Handling', () => {
        it('should log and throw an error when axios.get fails', async () => {
            const targetUrl = 'http://example.com';
            const errorMessage = 'Network Error';
            axios.get.mockRejectedValue(new Error(errorMessage));

            // Mock console.error to avoid cluttering test output, and to assert it was called
            const consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

            await expect(scrape(targetUrl)).rejects.toThrow(errorMessage);

            expect(consoleErrorSpy).toHaveBeenCalledWith('Error scraping:', errorMessage);

            consoleErrorSpy.mockRestore();
        });
    });

    describe('Happy Path', () => {
        it('should successfully scrape and save a snapshot', async () => {
            const targetUrl = 'http://example.com';
            const mockHtml = '<html><body><h1>Test</h1></body></html>';
            axios.get.mockResolvedValue({ data: mockHtml });

            // Mock the save method on the Snapshot instance
            const mockSave = jest.fn().mockResolvedValue(true);
            Snapshot.mockImplementation(() => {
                return {
                    save: mockSave,
                    timestamp: new Date()
                };
            });

            // Mock console.log to avoid cluttering test output
            const consoleLogSpy = jest.spyOn(console, 'log').mockImplementation(() => {});

            const result = await scrape(targetUrl);

            expect(axios.get).toHaveBeenCalledWith(targetUrl);
            expect(mockSave).toHaveBeenCalled();
            expect(result.save).toBeDefined();

            consoleLogSpy.mockRestore();
        });
    });
});
