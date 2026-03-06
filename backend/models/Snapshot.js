const mongoose = require('mongoose');

const SnapshotSchema = new mongoose.Schema({
    url: { type: String, required: true },
    htmlContent: { type: String, required: true },
    textContent: { type: String }, // For easier diffing
    timestamp: { type: Date, default: Date.now, index: -1 }
});

module.exports = mongoose.model('Snapshot', SnapshotSchema);
