const mongoose = require('mongoose');
const Diff = require('../../models/Diff');

describe('Diff Model Test', () => {
    it('should create and save a valid diff', async () => {
        const validDiff = new Diff({
            url: 'https://example.com',
            changes: [
                {
                    value: 'test',
                    added: true,
                    removed: false,
                    count: 1
                }
            ],
            summary: 'Added test'
        });

        // Test validation logic without saving to a real db
        const err = validDiff.validateSync();
        expect(err).toBeUndefined();

        expect(validDiff.url).toBe('https://example.com');
        expect(validDiff.changes.length).toBe(1);
        expect(validDiff.changes[0].value).toBe('test');
        expect(validDiff.changes[0].added).toBe(true);
        expect(validDiff.changes[0].removed).toBe(false);
        expect(validDiff.changes[0].count).toBe(1);
        expect(validDiff.summary).toBe('Added test');
        expect(validDiff.timestamp).toBeDefined();
    });

    it('should fail validation if url is missing', async () => {
        const diffWithoutUrl = new Diff({
            changes: [
                {
                    value: 'test',
                    added: true,
                    removed: false,
                    count: 1
                }
            ],
            summary: 'Added test'
        });

        const err = diffWithoutUrl.validateSync();
        expect(err).toBeDefined();
        expect(err.errors.url).toBeDefined();
        expect(err.errors.url.message).toBe('Path `url` is required.');
    });

    it('should set default timestamp if not provided', async () => {
        const diffWithDefaultTimestamp = new Diff({
            url: 'https://example.com'
        });

        expect(diffWithDefaultTimestamp.timestamp).toBeDefined();
    });
});
