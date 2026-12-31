# WordUp v65 — Stage 2 technical report

**Base:** WordUp v65 Stage 1.  
**Scope:** SRS audit and corrections only.  
**Dictionary/design/storage schema:** preserved.

## Findings and changes

1. **Three card ratings:** `again`, `hard`, and `know` now have distinct initial intervals (10 minutes, 1 day, and 3 days).
2. **Hard interval bug:** the previous calculation capped `prior * 1.2` at `prior`, so repeated `hard` successes never grew the interval. It now grows gradually by approximately 20% after each due review.
3. **Failure streaks:** failures reset repetitions, shorten the retry (10 minutes for card failure, 20 minutes for test failure), increase lapse count, and lower ease with a floor of 1.3.
4. **Per-word difficulty:** ease/lapse values remain attached to each word's existing schedule record and are bounded.
5. **Early reviews:** successful early reviews do not advance the due date.
6. **Recognition vs reproduction:** due words answered correctly in multiple-choice modes receive a modest 1.1 interval factor; correct typed answers and sentence construction receive a stronger 1.35 factor. A correct test answer only changes an existing schedule when the word is already due.
7. **Duplicate queue protection:** `allDue()` and `activePool()` deduplicate by headword; due items are ordered by their next due timestamp.
8. **Input safety:** unknown SRS rating values now throw an explicit error instead of silently falling through to the success branch.

## Files changed
- `index.html` — SRS algorithm, test-result scheduling, due queue deduplication, explanatory text, title/footer.
- `sw.js` — Stage 2 cache namespace.
- `README.md`, `CHANGELOG.md` — documentation.
- `tests/core.test.cjs` — removed duplicated stale SRS implementation from tests; retained normalization tests.
- `tests/srs-v65.test.cjs` — new tests that extract actual SRS/queue functions from `index.html`.
- `REPORT_v65_STAGE2.md` — this report.

## Automated tests
Command: `node --test tests/*.test.cjs`  
Result: **40 passed, 0 failed, 0 skipped.**

Coverage includes: all three card ratings; gradual hard interval growth; early success; 12 consecutive failures; ease bounds; per-word difficulty; recognition vs reproduction; test failures; unknown rating rejection; due-queue deduplication and sorting; Stage 1 storage/recovery/import tests; dictionary integrity.

## Compatibility checks
- Existing `wordup_*` localStorage keys remain unchanged.
- Existing schedule object shape remains unchanged; only values in the existing `lastRating` field may now include `test-recognition` and `test-recall`.
- No migration is required; old schedule records without `lapses` or `ease` still use the existing history-based fallback.
- Backup envelope and snapshot schema are unchanged.
- Dictionary content remains untouched.

## Not claimed as verified
Automated tests and static checks do not replace hands-on browser testing. The user confirmed Stage 1 deployment works, but Stage 2 still needs live testing of card ratings, test modes, and the updated deployed service-worker cache.
