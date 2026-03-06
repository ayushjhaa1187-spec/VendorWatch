const server = require('./server');
const cron = require('node-cron');
const scraper = require('./scraper');
const diffEngine = require('./diff_engine');
const mongoose = require('mongoose');
const dotenv = require('dotenv');

dotenv.config();

const PORT = process.env.PORT || 5000;
const MONGO_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/category_intel';

// Connect to MongoDB if not already connected
if (mongoose.connection.readyState === 0) {
    mongoose.connect(MONGO_URI)
        .then(() => console.log('MongoDB Connected in Index'))
        .catch(err => console.error(err));
}

// Start Server
const app = server.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

// Schedule Tasks (Every day at 9 AM)
cron.schedule('0 9 * * *', async () => {
    console.log('Running daily scraper job...');
    try {
        await scraper();
        await diffEngine();
        console.log('Daily job completed.');
    } catch (error) {
        console.error('Job failed:', error);
    }
});
