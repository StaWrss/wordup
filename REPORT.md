# WordUp Batch26.29 — importer hardening report

**Base archive:** `WordUp_Batch26_28_Plus_ALL_IN_ONE.zip`  
**Scope:** improve the dictionary intake pipeline without changing the app or active vocabulary.

## Changes

1. Added strict POS validation using all 37 distinct POS labels observed in the existing 3,320 active cards.
2. Unknown non-empty POS labels are flagged as `unknown_pos_label` and cannot be promoted.
3. Added same-headword/different-POS collision detection. These records are held for manual review because the current app learning-progress key is based on the headword.
4. Added report counters for unknown POS rejections and headword-collision reviews.
5. Expanded unit tests from 4 to 10.

## Verification

- Unit tests: **10/10 passed**.
- Active vocabulary: unchanged, 3,320 cards.
- UI and learning mechanics: unchanged.
- Runtime files changed: none.
- New active vocabulary cards: 0. This patch is importer hardening, not a vocabulary expansion batch.

## Important limitation

Strict structural checks cannot prove translation correctness, natural examples, or CEFR accuracy. Candidates still require linguistic review and reliable source provenance before activation.
