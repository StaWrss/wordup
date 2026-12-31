# WordUp v65 — Stage 1 technical report

**Base:** WordUp v64 archive supplied in this conversation (`WordUp_v64(1).zip`).  
**Build:** WordUp v65 — Stage 1 (data reliability only).  
**Scope:** storage, recovery, import/export validation, compatibility safeguards.  
**Code changes outside scope:** no redesign, no SRS algorithm changes, no dictionary edits, no new learning modes.

## 1. Summary

Stage 1 changes have been implemented in the supplied project. The existing two-slot snapshot format (`schema: 1`) and legacy `wordup_*` keys are retained. The app still stores progress locally in the browser. The SRS and all 2,230 dictionary records were left unchanged.

## 2. Changes made

### D-01 — localStorage access protection

- Added guarded wrappers for `getItem`, `setItem`, `removeItem`, and key enumeration.
- Browser storage access exceptions are surfaced to the save/import flows rather than being silently treated as successful writes.
- Startup can continue with safe defaults when storage is unavailable and displays a warning; saving is not falsely reported as successful.
- Migration and onboarding storage operations are guarded so storage denial does not abort initialization.

### D-02 — snapshot restore consistency

- Recovery now operates on an explicit allowlist of WordUp-owned data keys.
- Keys absent from the chosen snapshot are removed from the managed set, preventing stale managed values from being mixed with the restored state.
- Unrelated localStorage keys are not touched.
- Each restored key is read back and verified.
- If a restore write fails, the previous raw values are restored on a best-effort basis and recovery reports failure.
- The two-slot snapshot format and v64 snapshot key names are retained for compatibility.

### Snapshot commit and current progress

- The next snapshot is written to the slot opposite the newest confirmed valid snapshot.
- Snapshot content and commit pointer are verified after writing.
- If storage reads fail while selecting a slot, the commit is refused rather than overwriting a potentially valid but unreadable backup.
- Legacy mirror writes are read-back verified. A failed mirror write makes `persist()` report failure; the committed snapshot remains available for startup recovery.

### D-03 — persisted data validation

- Added field-aware validation when reading legacy values.
- Numeric counters and targets are checked for valid type and range.
- Word lists, schedules, daily counters, history, quiz history, streak, and placement result receive structural checks.
- Malformed raw values are quarantined under `wordup_corrupt_*` when the browser permits writing them, and safe defaults are used for that field.

### D-04 — import/export safety

- Import validation now checks known required fields, allowed field names, value types, schedule entries, history, quiz history, daily counters, streak, targets, and placement result.
- `placementResult: null` is accepted, fixing a valid empty-result backup edge case.
- Current raw progress is snapshotted before import.
- Imported legacy keys are written and read back before the new snapshot is committed.
- A failed partial import restores original raw values and resets the commit pointer to the pre-import recovery snapshot where storage permits.
- Export continues to call `persist()` first and is cancelled if current progress cannot be confirmed.

### Version/cache

- Visible app version updated to v65.
- Service Worker cache name changed from `wordup-pwa-v64` to `wordup-pwa-v65` so a deployed v65 does not intentionally reuse the v64 cache namespace.

## 3. Files changed

- `index.html` — storage adapter, validation, recovery, save verification, import transaction handling, version label.
- `sw.js` — cache namespace v65.
- `README.md` — version and compatibility notes.
- `CHANGELOG.md` — Stage 1 changes.
- `tests/storage-v65.test.cjs` — new tests that extract and execute the relevant functions from `index.html` against a fault-injectable storage mock.
- `REPORT_v65_STAGE1.md` — this report.

Existing learning logic, SRS implementation, CSS/layout, and dictionary data were not intentionally changed.

## 4. Automated test results

Command:

```bash
node --test tests/*.test.cjs
```

**Result: 38 passed, 0 failed, 0 skipped.**

The suite includes the existing v64 tests plus new Stage 1 cases for:

- localStorage read/write/remove failures;
- malformed legacy values and quarantine;
- two-slot alternation and pointer verification;
- recovery with stale managed keys;
- preservation of unrelated browser keys;
- damaged pointer fallback;
- damaged newest slot fallback;
- partial restore failure and rollback attempt;
- refusal to overwrite either snapshot slot when storage reads are unreliable;
- persisted field/type validation;
- v63/v64-style backup compatibility;
- empty `placementResult` import;
- malformed schedule and unknown-field rejection;
- successful import with a pre-import snapshot;
- failed partial import and rollback.

The existing tests for SRS and dictionary structure also passed. They were regression checks only; SRS was not modified in this stage.

## 5. Static checks

- All three inline JavaScript blocks extracted from `index.html` passed `node --check`.
- `sw.js` passed `node --check`.
- `manifest.webmanifest` parsed as valid JSON.
- HTML parsed with `lxml.html`.
- No duplicate HTML IDs were found (94 IDs checked).
- Dictionary comparison against the supplied v64 archive: 2,230 records in both versions; parsed dictionary arrays are identical.

## 6. Compatibility

- Legacy `wordup_*` key names remain unchanged.
- JSON backup envelope remains `app: "wordup"`, `version: 1`.
- Snapshot schema remains `schema: 1`.
- Existing v64 snapshot keys remain unchanged so existing recovery snapshots are discoverable.
- v63-style JSON backup with the legacy required fields is accepted by automated tests; absent later counters are initialized during import.
- No live user's storage was available, so migration against a real populated v63/v64 browser profile was not performed.

## 7. Not verified in this environment

- Full interactive browser session and real DevTools console inspection.
- Real browser localStorage quota/private-mode behavior on Safari, Chrome, Firefox, and mobile browsers.
- Physical-device import/export and restart flows.
- Actual deployed PWA update from v64 to v65 and offline installation.
- Crash/power-loss testing on a real device.

A headless Chromium attempt was made but timed out before producing a DOM snapshot. Therefore no claim of completed browser QA is made.

## 8. Known limitations / follow-up

- Browser storage APIs do not provide a multi-key transaction. The implementation uses a verified recovery snapshot and rollback attempts; a simultaneous failure of both the storage system and rollback cannot be made impossible by localStorage alone.
- Corrupt legacy values are quarantined only when the storage system still permits writes.
- A real v63 and v64 browser-profile migration test remains required before public release.
- Stage 1 does not close Stage 2–9. No SRS, exercise, placement-test, statistics, mobile-layout, or full PWA audit work was started here.

## 9. Release status

**Stage 1 implementation: completed in code.**  
**Automated tests: passed.**  
**Independent real-browser acceptance: pending.**

The ZIP is an engineering build for Stage 1, not a claim that the full WordUp v65 release is complete. Do not proceed to Stage 2 until the remaining browser/profile checks are accepted.
