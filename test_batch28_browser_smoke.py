"""Chromium DOM smoke tests for the bundled app markup.

The sandbox blocks navigation to local files/localhost, so this test injects the
real index.html and dictionary sidecar with an in-memory localStorage shim.
It checks UI behavior/layout, not Service Worker or GitHub Pages deployment.
"""
import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[1]
CHROMIUM = os.environ.get("WORDUP_CHROMIUM_EXECUTABLE", "/usr/bin/chromium")


def test_batch28_mobile_ui_smoke():
    if not Path(CHROMIUM).exists():
        pytest.skip("System Chromium is not available")
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    sidecar = (ROOT / "app" / "dictionary-extra.js").read_text(encoding="utf-8")
    storage_shim = """<script>(()=>{const m=new Map();const s={getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear(),key:i=>Array.from(m.keys())[i]??null};Object.defineProperty(s,'length',{get:()=>m.size});Object.defineProperty(window,'localStorage',{configurable:true,value:s});})()</script>"""
    html = html.replace('<script src="./dictionary-extra.js"></script>', storage_shim + "<script>" + sidecar + "</script>")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM)
        try:
            page = browser.new_page(viewport={"width": 320, "height": 720})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.set_content(html, wait_until="domcontentloaded")
            assert not page.evaluate("storageUnavailable")
            assert "В базе 5000 слов" in page.locator("#databaseInfo").inner_text()
            assert "Редакционно добавлено: 3088 слов" in page.locator("#databaseInfo").inner_text()
            page.locator("#onboarding").evaluate("el => el.hidden = true")

            # Active Recall: valid answer, strict rejection, no duplicate submission.
            page.locator("[data-go=learn-cards]").click()
            page.locator("#activeRecallToggle").click()
            answer = page.evaluate("variants(activePool()[index].translation)[0]")
            page.locator("#recallInput").fill(answer)
            page.locator("#recallSubmit").click()
            assert page.locator("#recallFeedback").get_attribute("data-result") == "correct"
            page.locator("#know").click()
            assert page.locator("#recallFeedback").is_hidden()
            page.locator("#recallInput").fill("совершенно неверный ответ")
            page.locator("#recallSubmit").click()
            assert page.locator("#recallFeedback").get_attribute("data-result") == "wrong"
            before = page.evaluate("Object.keys(history).length")
            page.evaluate("submitRecall()")
            assert page.evaluate("Object.keys(history).length") == before
            page.locator("#again").click()

            # Check every primary screen at the requested mobile widths.
            for screen in ("learn-cards", "dictionary", "stats", "test"):
                page.locator(f"[data-go={screen}]").click()
                for width in (320, 360, 375, 390):
                    page.set_viewport_size({"width": width, "height": 720})
                    page.wait_for_timeout(40)
                    dims = page.evaluate("({scroll:document.documentElement.scrollWidth,inner:innerWidth})")
                    assert dims["scroll"] <= dims["inner"], (screen, width, dims)
            assert not errors, errors
        finally:
            browser.close()
