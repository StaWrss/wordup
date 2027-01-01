# Batch28 audit note

The full development and QA report is in the repository root at `BATCH28_REPORT.md`.

Baseline archive: the user-provided `WordUp_Batch27.zip` only.
Final active dictionary: 3,465 cards (2,230 core + 1,235 sidecar), including 145 Batch28 editorial additions.
Final automated run: 34 passed, 1 skipped. The skipped legacy navigation test was blocked by the sandbox; the separate Chromium DOM smoke passed.

Batch28 does not alter the localStorage schema, backup format, or SRS algorithm. See the root report for detailed counts, limitations and publication steps.
