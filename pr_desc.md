🎯 **What:** The `Diff` model (`backend/models/Diff.js`) was lacking test coverage. Added tests to ensure proper validation logic is enforced.
📊 **Coverage:** The test suite now validates that a diff model creates successfully when provided valid inputs, fails schema validation correctly when a required `url` field is omitted, and appropriately defaults the timestamp field when not explicitly given.
✨ **Result:** Improved test coverage for the diff model, establishing a safeguard for catching regression bugs if the schema changes in the future.
