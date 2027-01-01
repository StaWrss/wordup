WordUp Batch29 — publication package

GitHub Pages publication folder: WordUp/app/

Upload the CONTENTS of the app/ folder to the root of your existing GitHub Pages repository (or to the configured publishing directory). Do not upload the parent WordUp/ folder as a nested directory. Keep index.html, dictionary-extra.js, sw.js, manifest.webmanifest, .nojekyll and all icons together.

If using GitHub Pages from a branch, select Settings → Pages → Deploy from a branch → main → /(root). GitHub Pages branch publishing normally offers the repository root or /docs; if you use /docs, copy the contents of app/ into docs/ and select /docs.

The tools/, tests/ and docs/ directories are development and QA materials and are not required to be served publicly.

After deployment:
1. Open the published site while online.
2. Confirm that the app loads and the word list appears; the active dictionary should contain 3,498 cards.
3. Check that existing progress is still present before clearing any browser/site data.
4. Test Active Recall with a correct, incorrect and almost-correct answer.
5. On iPhone, open the site in Safari and verify the keyboard, buttons and bottom navigation.
6. If an installed PWA shows an old version, close it and reopen it online so the new Service Worker can install and activate.

Batch29 changes the Service Worker cache name only; it does not intentionally reset or migrate local user data. Make an in-app backup before deployment as a precaution.

See BATCH29_REPORT.md for changes, exact counts, test results and limitations.
