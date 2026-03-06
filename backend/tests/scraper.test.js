const axios = require('axios');
const scrape = require('../scraper');
const Snapshot = require('../models/Snapshot');

jest.mock('axios');
jest.mock('../models/Snapshot', () => {
  return jest.fn().mockImplementation((data) => {
    return {
      ...data,
      save: jest.fn().mockResolvedValue()
    };
  });
});

describe('scraper', () => {
    beforeEach(() => {
        jest.clearAllMocks();
    });

    it('should scrape successfully', async () => {
        const mockHtml = '<html><body><h1>Test</h1></body></html>';
        axios.get.mockResolvedValue({ data: mockHtml });

        const result = await scrape('http://example.com');

        expect(axios.get).toHaveBeenCalledWith('http://example.com');
        expect(Snapshot).toHaveBeenCalledWith(expect.objectContaining({
            url: 'http://example.com',
            htmlContent: mockHtml,
            textContent: 'Test',
        }));

        // Ensure timestamp is being set
        expect(Snapshot.mock.calls[0][0].timestamp).toBeInstanceOf(Date);

        // Check returned value
        expect(result.htmlContent).toBe(mockHtml);
        expect(result.textContent).toBe('Test');
        expect(result.save).toHaveBeenCalled();
    });

    it('should use default URL when no URL provided', async () => {
        const mockHtml = '<html><body><h1>Default</h1></body></html>';
        axios.get.mockResolvedValue({ data: mockHtml });

        await scrape();

        expect(axios.get).toHaveBeenCalledWith('https://render.com/pricing');
        expect(Snapshot).toHaveBeenCalledWith(expect.objectContaining({
            url: 'https://render.com/pricing',
        }));
    });

    it('should handle errors gracefully', async () => {
        axios.get.mockRejectedValue(new Error('Network error'));

        await expect(scrape('http://example.com')).rejects.toThrow('Network error');
    });

    it('should strip excessive whitespace from text content', async () => {
        const mockHtml = '<html><body>   <p>Hello</p>  \n\n <div>World</div>   </body></html>';
        axios.get.mockResolvedValue({ data: mockHtml });

        const result = await scrape('http://example.com');

        expect(result.textContent).toBe('Hello World');
    });
});
