"""Optional Playwright smoke test. Skips cleanly when the sandbox blocks browsers."""
import json
import os
from pathlib import Path

import pytest

playwright_api = pytest.importorskip('playwright.sync_api')
from playwright.sync_api import sync_playwright, Error

URL = (Path(__file__).parent.parent / 'app' / 'index.html').as_uri()


def test_active_recall_mobile_browser_smoke():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(executable_path=os.environ.get("WORDUP_CHROMIUM_EXECUTABLE") or None)
        except Error as exc:
            pytest.skip(f'Chromium is unavailable in this environment: {exc}')
        try:
            page = browser.new_page(viewport={'width': 320, 'height': 640})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            try:
                page.goto(URL, wait_until='domcontentloaded')
            except Error as exc:
                if 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(exc):
                    pytest.skip('Browser navigation is blocked by the execution environment.')
                raise

            js = page.evaluate
            js("document.getElementById('onboarding').hidden=true")
            page.click('[data-go=learn-cards]')

            def visible(element_id):
                return page.locator('#' + element_id).is_visible()

            def word():
                return js('activePool()[index].word')

            def translation():
                return js('variants(activePool()[index].translation)[0]')

            def last_kind(current_word):
                return js('(w)=>(history[w]||[]).slice(-1)[0]?.kind', current_word)

            assert visible('know') and visible('again') and not visible('recallInput')
            page.click('#activeRecallToggle')
            assert visible('recallInput') and visible('recallSubmit') and visible('again') and not visible('know')

            for answer, result, button, expected in [
                (None, 'correct', 'know', 'know'),
                ('ыыыыыы', 'wrong', 'again', 'again'),
                ('ыыыыыы', 'wrong', 'know', 'know'),
                ('', 'dontknow', 'again', 'again'),
            ]:
                page.wait_for_timeout(400)
                current_word = word()
                if answer == '':
                    page.click('#again')
                else:
                    page.fill('#recallInput', answer or translation())
                    page.click('#recallSubmit')
                assert page.get_attribute('#recallFeedback', 'data-result') == result, (result, current_word)
                page.click('#' + button)
                assert last_kind(current_word) == expected, (current_word, last_kind(current_word), expected)
                assert visible('recallSubmit') and not visible('recallFeedback')

            assert js("gradeAnswer('температурa','температура')") == 'partial'
            assert js("gradeAnswer('знать','не знать')") != 'correct'
            assert js('document.documentElement.scrollWidth<=innerWidth'), 'horizontal scroll'
            before = js('JSON.stringify(history)')
            page.reload()
            assert js('JSON.stringify(history)') == before, 'progress lost after reload'
            assert not errors, errors
            summary = js("({words:WORDS.length,levels:WORDS.reduce((a,w)=>(a[w.level]=(a[w.level]||0)+1,a),{})})")
            print('BROWSER OK', json.dumps(summary, ensure_ascii=False))
        finally:
            browser.close()
