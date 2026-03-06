const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const dotenv = require('dotenv');
const Diff = require('./models/Diff');
const Snapshot = require('./models/Snapshot');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;
const MONGO_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/category_intel';

app.use(cors());
app.use(express.json());

mongoose.connect(MONGO_URI)
    .then(() => console.log('MongoDB Connected'))
    .catch(err => console.error('MongoDB connection error:', err));

app.get('/api/diffs', async (req, res) => {
    try {
        const diffs = await Diff.find().sort({ timestamp: -1 }).limit(20);
        res.json(diffs);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

app.get('/api/snapshots', async (req, res) => {
    try {
        const snapshots = await Snapshot.find().sort({ timestamp: -1 }).select('url timestamp _id');
        res.json(snapshots);
    } catch (err) {
        res.status(500).json({ error: err.message });
    }
});

app.get('/', (req, res) => {
    res.send('Category Intelligence API is running');
});

// Only listen if run directly, not when imported
if (require.main === module) {
    app.listen(PORT, () => console.log(`Server running on port ${PORT}`));
}

module.exports = app;
