const mongoose = require('mongoose');

const DiffSchema = new mongoose.Schema({
    url: { type: String, required: true },
    timestamp: { type: Date, default: Date.now },
    changes: [
        {
            value: String,
            added: Boolean,
            removed: Boolean,
            count: Number
        }
    ],
    summary: String
});

module.exports = mongoose.model('Diff', DiffSchema);
