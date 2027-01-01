WordUp Batch26.31 — full upgrade package

Publication root: app/

Upload the CONTENTS of the app/ folder to the root of the existing GitHub Pages deployment (or the configured publishing directory), replacing files with the same names. Keep index.html, dictionary-extra.js, sw.js, manifest.webmanifest and all icons together.

The tools/, tests/ and docs/ directories are development and QA materials. They are included in this ZIP for completeness, but are not required to be served publicly.

After deployment:
1. Open the published app once while online.
2. If an old PWA screen remains, close the installed app and reopen it online so the new Service Worker can install and activate.
3. Check the card rating buttons and Active Recall on iPhone.
4. Confirm existing progress is still present before clearing any browser/site data.

Batch26.31 does not intentionally migrate, reset or delete local user data. Keep a current in-app backup before deployment as a precaution.

See REPORT_v31.md for exact changes, test results and known limitations.
