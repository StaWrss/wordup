# WordUp Batch26.27 audit and Batch26.28+ work report

**Audit date:** 2027-01-01  
**Input:** `WordUp_Batch26_27_Publication.zip`  
**Policy:** preserve UI, card flow, spaced repetition, storage keys, backup format and existing IDs/data.

## Baseline

| Metric | Verified value |
|---|---:|
| `CORE_WORDS` | 2,230 |
| `WORDUP_EXTRA_WORDS` | 1,090 |
| Total active cards | **3,320** |
| Exact duplicate `(normalized word, normalized POS)` pairs | 0 |
| Word-only collisions (potential homographs / duplicate senses) | 0 |
| Core cards missing translation | 0 |
| Core cards missing example / exampleRu / POS / level | 0 each |
| Core cards missing `source` | 1,495 |
| Extra cards missing required existing fields (`word`, `translation`, `example`, `exampleRu`, `pos`, `level`, `source`) | 0 |

### Baseline by CEFR

| Level | Core | Extra | Total |
|---|---:|---:|---:|
| A1 | 375 | 243 | 618 |
| A2 | 371 | 244 | 615 |
| B1 | 411 | 401 | 812 |
| B2 | 371 | 136 | 507 |
| C1 | 347 | 36 | 383 |
| C2 | 355 | 30 | 385 |
| **Total** | **2,230** | **1,090** | **3,320** |

## Findings

1. Runtime data shape is compact: `level`, `word`, `translation`, `example`, `exampleRu`, `pos`, and optional `source`. The sidecar is loaded before the app script and concatenated into `WORDS`.
2. Existing `currentWords(level)` combines core and sidecar words per CEFR level. New active cards therefore need a valid level; records with unknown CEFR must remain staged and must not enter the active sidecar.
3. Dictionary search and card display use word, translation, examples and POS. The app does not currently display a definition field. A `definition` property can be preserved as additional metadata without changing the UI or learning mechanics.
4. Existing core cards without provenance are left untouched. Their original source cannot be reconstructed reliably from the archive.
5. The backup and localStorage code was not modified. No UI, navigation, scheduling, card interaction or storage code was changed.
6. The baseline has no exact lexical duplicates under normalized word+POS and no same-headword collisions. This does not establish semantic uniqueness across senses or translation accuracy.

## Batch26.28+ implementation

- Added `tools/import_dictionary.py`, standard-library only.
- Accepts CSV, TSV and JSON, with common source-column aliases.
- Normalizes headwords for duplicate checks; permits same spelling with different POS.
- Maps common English POS labels to existing Russian POS labels.
- Preserves unknown CEFR as null; unknown or invalid CEFR cannot be promoted.
- Records source, definition, frequency, score, status and QA flags.
- Separates candidate staging from active output. Default operation never emits an active sidecar; `--promote` is explicit.
- Supports duplicate checks against both `index.html` (`CORE_WORDS`) and `dictionary-extra.js`.
- Adds a conservative deterministic quality gate. This is a structural filter, not an automated semantic proof: it cannot certify that a translation is correct or an example is idiomatic.
- Added four unit tests for unknown CEFR handling, POS mapping, normalization and invalid headword rejection.

## Actual vocabulary expansion in this batch

**0 new active cards. 0 fully verified additions. 0 imported external candidates.**

This is intentional rather than inflating the result: the external source archives could not be downloaded in this execution environment (DNS/network resolution failures from the file-processing runtime). No wordlists or translations were fabricated, and no candidates were counted as accepted cards. The importer and source register are delivered so the next licensed source dump can be ingested in a reproducible way.

## Tests performed

- ZIP extraction and archive inventory: passed (11 files).
- Parsed both dictionary arrays as JSON: passed.
- Structural counts and duplicate checks: passed.
- Python importer syntax compilation: passed.
- Unit tests: **4/4 passed**.
- JavaScript syntax check (`node --check`) on all three non-empty inline scripts in `index.html`: passed.
- Application runtime / browser interaction test: not run in this environment.
- iPhone / Safari test: not performed.
- Backup round-trip: not exercised; backup code was not changed.

## Known limitations / next steps

1. Acquire the official CEFR-J 1.6 wordlist and verify its downloaded archive and attribution conditions. It contains 7,801 POS-tagged items and 6,868 distinct headwords A1-B2, but is not a Russian bilingual dictionary and has an explicit data-incompleteness disclaimer.
2. Acquire FreeDict English-Russian 2026-12-07 (download index lists 64,670 headwords), then inspect the archive's exact license and file format before import. The download index alone is not enough to clear redistribution rights.
3. Use Open English WordNet 2026 for sense-separated definitions and POS, not for CEFR assignment or Russian translation. Use a separate frequency/corpus source to rank candidate utility.
4. Do not assign C1/C2 from the current CEFR-J wordlist; it covers A1-B2 only. Do not infer CEFR from word rarity or model intuition.
5. Add a sense identifier / sense-aware duplicate model before importing large multi-sense lexical datasets. Current app storage keys progress by `word`, so homographs with multiple POS/senses may collide in progress tracking; changing this would require a separately planned compatibility migration and was deliberately not attempted.
6. Add an end-to-end browser test and a backup export/import round-trip in a browser environment before a public release.

## Batch26.29 follow-up hardening

The intake tool now validates POS labels against the complete set observed in the existing application dictionary. A non-empty but unrecognized POS label is flagged as `unknown_pos_label` and rejected from promotion. This closes the earlier gap where any arbitrary non-empty POS string could receive the full POS score.

The tool also detects same-headword/different-POS collisions against existing cards and within an incoming batch. Such records receive `headword_collision_progress_key_review` and are held for manual review rather than promoted, because the current app learning-progress key is based on the headword. This is a conservative compatibility guard, not a resolution of the underlying app data-model limitation.

Unit tests increased from 4 to 10; all 10 pass. No app UI, active dictionary content, storage keys, or learning mechanics were modified.
