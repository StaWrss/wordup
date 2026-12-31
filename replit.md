# WordUp — Replit Agent project instructions

You are continuing an existing English vocabulary learning product. Do not rebuild it from scratch.

## Product principles
- Preserve the existing visual identity: dark, calm, minimal, readable, mobile-first.
- Preserve all current learning features and the vocabulary dataset unless a verified bug requires a change.
- Prioritize correctness, clarity, accessibility, and mobile usability over adding features.
- Avoid introducing accounts, cloud sync, payments, analytics, or external services without explicit approval.
- Keep the app usable without a backend. Progress is currently stored locally in the browser; do not silently change this behavior.

## Before editing
1. Read the entire `index.html`, `manifest.webmanifest`, and `sw.js`.
2. Map the existing sections, event handlers, localStorage keys, backup/import behavior, and vocabulary data structure.
3. Create a baseline report of current features and risks before changing anything.
4. Do not delete, rename, or migrate localStorage keys without a backwards-compatible migration and a clear explanation.

## Required validation
- Check JavaScript syntax and browser console errors.
- Test all main flows: first visit/placement test, learning cards, reveal/rating buttons, quiz modes, dictionary search/filter, progress, import/export, and reset confirmation.
- Test narrow mobile widths (320, 360, 390, 430 px) and desktop.
- Check horizontal overflow, clipped content, touch target sizes, keyboard focus, and safe-area spacing.
- Verify service worker registration, cache install, offline navigation, and update behavior on HTTPS.
- Never claim a test passed unless it was actually run. Clearly separate automated checks from real browser/device checks.

## Change management
- Make small, reviewable changes. Keep a backup before substantial edits.
- Do not replace the vocabulary database with generated filler or change CEFR labels without evidence.
- Do not invent word counts or quality metrics. Compute them from the actual dataset and report the method.
- Keep the app as a static PWA unless a concrete requirement justifies a backend.
- Explain every meaningful change and list tests that were and were not performed.
