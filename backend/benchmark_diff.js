const assert = require('assert');

function runLegacy(changes) {
    const start = performance.now();
    const resultChanges = changes.map(c => ({
        value: c.value,
        added: c.added,
        removed: c.removed,
        count: c.count
    }));
    const summary = `Detected ${changes.filter(c => c.added).length} additions and ${changes.filter(c => c.removed).length} removals.`;
    const end = performance.now();
    return {
        time: end - start,
        result: { changes: resultChanges, summary }
    };
}

function runOptimized(changes) {
    const start = performance.now();
    let addedCount = 0;
    let removedCount = 0;
    const resultChanges = [];

    for (const c of changes) {
        resultChanges.push({
            value: c.value,
            added: c.added,
            removed: c.removed,
            count: c.count
        });
        if (c.added) addedCount++;
        if (c.removed) removedCount++;
    }

    const summary = `Detected ${addedCount} additions and ${removedCount} removals.`;
    const end = performance.now();
    return {
        time: end - start,
        result: { changes: resultChanges, summary }
    };
}

// Generate mock data
const numElements = 1000000;
console.log(`Generating ${numElements} change objects...`);
const mockChanges = [];
for (let i = 0; i < numElements; i++) {
    const type = Math.random();
    mockChanges.push({
        value: `word${i}`,
        added: type > 0.7,
        removed: type < 0.3,
        count: Math.floor(Math.random() * 10)
    });
}

console.log('Running legacy baseline...');
const legacy = runLegacy(mockChanges);
console.log(`Legacy time: ${legacy.time.toFixed(4)}ms`);

console.log('Running optimized check...');
const optimized = runOptimized(mockChanges);
console.log(`Optimized time: ${optimized.time.toFixed(4)}ms`);

// Verification
console.log('Verifying correctness...');
assert.strictEqual(legacy.result.summary, optimized.result.summary);
assert.strictEqual(legacy.result.changes.length, optimized.result.changes.length);
for (let i = 0; i < legacy.result.changes.length; i++) {
    assert.strictEqual(legacy.result.changes[i].value, optimized.result.changes[i].value);
    assert.strictEqual(legacy.result.changes[i].added, optimized.result.changes[i].added);
    assert.strictEqual(legacy.result.changes[i].removed, optimized.result.changes[i].removed);
    assert.strictEqual(legacy.result.changes[i].count, optimized.result.changes[i].count);
}
console.log('Correctness verified!');

const improvement = ((legacy.time - optimized.time) / legacy.time) * 100;
console.log(`Improvement: ${improvement.toFixed(2)}%`);
