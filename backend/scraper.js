const axios = require('axios');
const cheerio = require('cheerio');
const Snapshot = require('./models/Snapshot');
const mongoose = require('mongoose');
require('dotenv').config();

// Default target if none provided
const DEFAULT_TARGET_URL = 'https://render.com/pricing';

async function scrape(targetUrl = DEFAULT_TARGET_URL) {
    try {
        console.log(`Fetching ${targetUrl}...`);
        const response = await axios.get(targetUrl);
        const html = response.data;

        const $ = cheerio.load(html);
        const textContent = $('body').text().replace(/\s+/g, ' ').trim();

        // Save to Database
        const snapshot = new Snapshot({
            url: targetUrl,
            htmlContent: html,
            textContent: textContent,
            timestamp: new Date()
        });

        await snapshot.save();
        console.log(`Snapshot saved for ${targetUrl} at ${snapshot.timestamp}`);
        return snapshot;
    } catch (error) {
        console.error('Error scraping:', error.message);
        throw error;
    }
}

// Allow running directly
if (require.main === module) {
    const mongoURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/category_intel';

    mongoose.connect(mongoURI)
        .then(() => {
            console.log('Connected to MongoDB');
            return scrape();
        })
        .then(() => {
            console.log('Done');
            mongoose.disconnect();
        })
        .catch(err => {
            console.error(err);
            mongoose.disconnect();
        });
}

module.exports = scrape;
