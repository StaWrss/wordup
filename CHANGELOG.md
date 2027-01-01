# Batch32 — vocabulary expansion

- Added 11 unique editorial cards after exact normalized-headword deduplication.
- Distribution: B1: 1, B2: 5, C1: 4, C2: 1.
- Updated PWA cache key to `wordup-pwa-batch32-20270101`.
- Existing learning logic and storage schema were not changed.

# Batch30 — 2027-01-01

- Добавлено 110 новых слов и устойчивых выражений; активный словарь вырос до 3 608 карточек.
- Обновлён ключ кэша Service Worker до `wordup-pwa-batch30-20270101-r1`.
- Добавлены автоматические проверки Batch30 и обновлены ожидания предыдущих smoke/regression тестов.
- Добавлен `data/batch30-cards.json` для аудита и повторного использования партии.

## Batch27
- Исправлена проверка Active Recall (раньше каждый ответ становился ошибкой).
- Три результата проверки и ручное подтверждение.
- Новый кэш, браузерный тест.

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


## Batch26.31.5 — Active Recall input visibility
- Fixed CSS cascade conflict that hid the answer input even when Active Recall was enabled.
- Restored visible translation input and added a touch-friendly "Проверить" button beside it.
- Kept "Не знаю" below the input; inactive mode remains "Знаю" + "Не знаю".
- Added mobile sizing and Enter-key submission support.


## WordUp Batch28 — 2027-01-01

- Expanded the active dictionary from 3,320 to **3,465 cards** (+145).
- Added 36 A1, 41 A2, 34 B1, 33 B2 and 1 C1 card; no C2 additions were promoted because no candidate passed a sufficiently reliable level check.
- Added a builder for original editorial cards with duplicate checks against both the core dictionary and sidecar.
- Added a strict active-headword collision guard because progress is currently keyed by headword; 15 same-headword/different-POS candidates were held out rather than activated.
- Tightened Active Recall normalization for Unicode, case, whitespace, punctuation and ё/е; one typo in a long translation may be marked “almost”, but partial-word guesses and multiple errors remain incorrect.
- Preserved the existing SRS algorithm, progress keys, backup format and data migration behavior after regression tests found no reason to change them.
- Bumped the Service Worker cache to `wordup-pwa-batch28-20270101-r1`.
- Added dictionary, Active Recall, SRS, backup/rollback, undo and Chromium mobile-layout tests.
- Verification: **34 passed, 1 skipped**. The skipped legacy full-navigation browser test is blocked by the sandbox; the added Chromium DOM smoke test passed at 320, 360, 375 and 390 px.

## Batch29 — 2027-01-01
- Added 33 curated vocabulary cards across A1–C1, with original examples and Russian translations.
- Updated the mobile browser smoke expected editorial-card count.
- Bumped the Service Worker cache key to `wordup-pwa-batch29-20270101-r1`.
- No changes to SRS, backup schema, or learning-state storage.


## WordUp Batch31 — 2027-01-01
- Проверено 82 лексических кандидата на пересечения; 81 уже присутствовал в активном словаре. Добавлена 1 новая карточка A1 (`forehead`), итог — 3 609 карточек.
- Исправлен устаревший ожидаемый счётчик в мобильном smoke-тесте и добавлен Batch31 regression test.
- Исправлена арифметическая ошибка в распределении Batch30 по CEFR.
- Обновлён Service Worker cache key.

## Batch33 — 2027-01-01
- Added 5 unique curated vocabulary cards across B1–C2.
- Updated dictionary sidecar and PWA cache key.
- No changes to SRS, Active Recall, or progress storage.


## Batch34 — 2027-01-01
- Added 3 unique curated vocabulary cards across A2, B1, B2 and C1.
- Expanded practical, academic, social, technology and policy-related vocabulary; included contextual examples and Russian translations.
- Updated dictionary sidecar, batch manifest and PWA cache key.
- No changes to SRS, Active Recall, progress storage or interface.


## Batch34 — 2027-01-01
- Added 18 unique curated vocabulary cards across A2, B1, B2 and C1.
- Expanded practical, academic, social, technology and policy-related vocabulary; included contextual examples and Russian translations.
- Updated dictionary sidecar, batch manifest and PWA cache key.
- No changes to SRS, Active Recall, progress storage or interface.

## Batch35 — 2027-01-01
- Добавлено 16 уникальных карточек тематического расширения.
- Обновлён дополнительный словарь и manifest `data/batch35-cards.json`.
- Обновлён smoke-тест счётчика словаря.


## Batch45 — 2027-01-01
- Добавлено 67 уникальных карточек; активный словарь вырос с 4 933 до 5 000 слов.
- Проверены точные совпадения нормализованных написаний с CORE_WORDS и дополнительным словарём.
- Обновлены batch45-cards.json и ключ кеша PWA.
- Код интерфейса, SRS, Active Recall и хранение прогресса не менялись.
