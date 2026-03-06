const mongoose = require('mongoose');
const diff = require('diff');
const Snapshot = require('./models/Snapshot');
const Diff = require('./models/Diff');
require('dotenv').config();

const DEFAULT_TARGET_URL = 'https://render.com/pricing';

async function generateDiff(targetUrl = DEFAULT_TARGET_URL) {
    try {
        console.log(`Fetching recent snapshots for ${targetUrl}...`);
        const snapshots = await Snapshot.find({ url: targetUrl })
            .sort({ timestamp: -1 })
            .limit(2);

        if (snapshots.length < 2) {
            console.log('Not enough snapshots to compare.');
            return null;
        }

        const newSnapshot = snapshots[0];
        const oldSnapshot = snapshots[1];

        console.log(`Comparing ${newSnapshot.timestamp} with ${oldSnapshot.timestamp}...`);

        // Use diffWords for a readable text diff
        const diffs = diff.diffWords(oldSnapshot.textContent, newSnapshot.textContent);

        const changes = diffs.filter(part => part.added || part.removed);

        if (changes.length > 0) {
            console.log(`${changes.length} changes detected.`);

            let addedCount = 0;
            let removedCount = 0;
            const mappedChanges = [];

            for (const c of changes) {
                mappedChanges.push({
                    value: c.value,
                    added: c.added,
                    removed: c.removed,
                    count: c.count
                });
                if (c.added) addedCount++;
                if (c.removed) removedCount++;
            }

            const diffRecord = new Diff({
                url: targetUrl,
                timestamp: new Date(),
                changes: mappedChanges,
                summary: `Detected ${addedCount} additions and ${removedCount} removals.`
            });

            await diffRecord.save();
            console.log('Diff record saved.');
            return diffRecord;
        } else {
            console.log('No significant changes detected.');
            return null;
        }
    } catch (error) {
        console.error('Error in diff engine:', error.message);
        throw error;
    }
}

// Allow running directly
if (require.main === module) {
    const mongoURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/category_intel';

    mongoose.connect(mongoURI)
        .then(() => {
            console.log('Connected to MongoDB');
            return generateDiff();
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

module.exports = generateDiff;
