# Batch26.28+ changes

- Audited Batch26.27 archive and recorded baseline counts.
- Added staged CSV/TSV/JSON dictionary importer with normalization, duplicate checks, POS mapping, CEFR validation, source provenance, quality flags and reporting.
- Added unit tests and external-source/license register.
- No UI, card flow, spaced repetition, storage keys, backup format or existing vocabulary records were changed.
- No new cards were activated because licensed source dumps could not be retrieved in the execution environment.

## Batch26.29 — importer quality gate hardening
- Unknown POS labels are now explicitly flagged and cannot pass the required-field gate.
- Added a whitelist of all POS labels observed in the existing 3,320-card application dictionary.
- Added a safety hold for same-headword/different-POS candidates because current learning progress is keyed by headword and can collide across senses/parts of speech.
- Expanded importer unit coverage from 4 to 10 tests.
- No active dictionary cards or app runtime files were changed.

# Batch26.30 — Dictionary & Progress Upgrade

- Added CEFR level filtering in the dictionary.
- Added a review-needed filter and dictionary sorting by alphabet, CEFR level, and difficulty.
- Added CSV export for the currently filtered dictionary results.
- Added a seven-day activity view to the progress dashboard.
- Improved narrow-screen layout for dictionary controls.
- Bumped the service-worker cache name to force clients to load the updated interface.
- Preserved the active vocabulary, local progress schema, backup format, importer, and spaced-repetition logic.
- Verification: importer tests 10/10 passed; all four inline JavaScript blocks pass `node --check`.


## Batch26.31 — UI Fix + Full App Upgrade
- Fixed the card rating controls with an explicit equal two-column layout, avoiding conflicting flex/grid behavior.
- Improved wrapping for long headwords, translations and examples.
- Added responsive layouts for card tools and Active Recall input.
- Bumped the Service Worker cache to `wordup-pwa-batch26-31-20270101`.
- Added 5 regression tests for card layout, wrapping, cache version and active dictionary integrity.
- Verification: 15/15 Python tests passed; all 3 inline JavaScript blocks and Service Worker passed `node --check`; active dictionary contains 3,320 structurally complete cards and no exact normalized `word + pos` duplicates.
- No new vocabulary cards were added; no verified licensed bilingual source was available in the archive.
- iPhone/Safari visual QA and browser backup round-trip remain untested.


## Batch26.31.1 — UI correction from iPhone screenshots
- Removed the Dictionary CSV export button.
- Removed the card audio control and the optional typed-recall row from the learning-card screen.
- Fixed the empty undo-action row that reserved visible layout space while its button was hidden.
- Simplified inactive Active Recall mode to the two rating actions: Don't know / Know.
- Simplified active Active Recall mode to Show translation / Don't know; after revealing, Show translation becomes Know.
- Kept the Active Recall mode switch compact and retained progress undo and backup/export features.
- Added three regression tests; full suite now passes 18/18.


## Batch26.31.2 — Active Recall answer input
- Replaced the Active Recall "Показать перевод" action with a translation input and "Проверить" button.
- Kept the "Не знаю" action available before reveal.
- Checking a non-empty answer reveals the translation and then offers the normal "Не знаю" / "Знаю" rating.
- Tapping the card itself reveals the translation at any time.
- Enter key submits the input; blank answers are not submitted.


## Batch26.31.3 — distinct Active Recall modes
- Active Recall OFF displays only "Знаю" and "Не знаю".
- Active Recall ON displays the translation input, "Проверить", and "Не знаю"; "Знаю" stays hidden, including after tapping the card to reveal the answer.
- Added regression tests for strict separation of the two modes.


## Batch26.31.4 — one Active Recall toggle
- Kept exactly one original Active Recall toggle with ON/OFF states.
- OFF shows only "Знаю" and "Не знаю".
- ON shows the translation input and "Не знаю"; removed the extra "Проверить" button. Enter submits, and tapping the card reveals the translation.
- Bumped Service Worker cache key for reliable update delivery to iPhone/PWA clients.
