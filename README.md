# WordUp dictionary import pipeline

Python 3.9+; standard library only. The tool accepts CSV, TSV and JSON. It never writes into `index.html` or `dictionary-extra.js` directly and does not change application storage or learning logic.

## Run

```bash
python tools/import_dictionary.py incoming.csv --existing dictionary-extra.js --out build/import-001
python tools/import_dictionary.py incoming.tsv --existing dictionary-extra.js --out build/import-001 --promote
```

Without `--promote`, all outputs are staging files only. `candidates.json` records every input row, score, status and QA flags. `eligible.json` contains records passing deterministic field checks. `report.json` and `report.txt` summarize the batch. With `--promote`, `dictionary-extra-import.js` is emitted in the current app's established sidecar format; it contains only eligible rows. Review that file and merge it into the sidecar only after QA.

## Accepted column aliases

`word/headword/lemma`, `translation/russian/ru`, `pos/part_of_speech`, `level/cefr`, `definition/gloss`, `example/example_en`, `example_ru/exampleRu`, `source/provenance`, `frequency/freq/zipf`.

CEFR values must be one of A1, A2, B1, B2, C1, C2. Unknown values stay null and cannot be promoted. POS aliases map common English labels to the application's Russian POS labels. Existing cards are checked by normalized headword as well as `word + pos`. The application currently keys learning progress by headword, so a second active card with the same spelling but another POS would share its schedule and history. Such candidates are held for manual review and must not be promoted until the app has a sense-aware progress key. A repeated translation is not treated as a duplicate because polysemy and translation ambiguity need sense-level review.

## Quality gate

A card can become eligible only if it has a valid English headword, Cyrillic translation, POS, known CEFR, source, usable English example and Russian example translation, and reaches the configured score (default 90). A definition and frequency improve the score. This is a conservative structural gate, not a semantic translation verifier: example naturalness, definition accuracy and CEFR validity still need independent source corroboration or editorial review. The importer deliberately does not invent definitions, examples, translations, frequencies or CEFR levels.
