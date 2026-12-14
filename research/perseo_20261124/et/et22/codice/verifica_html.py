"""Verifica facoltativa con Playwright e Chromium locali."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_BIN"))
    for width in [390,1250]:
        p=browser.new_page(viewport={"width":width,"height":920},locale="it-IT")
        errors=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.goto(Path("Perseo_ET22_Affidabilita.html").resolve().as_uri())
        assert not errors,errors
        for m in ["USA","EU","TR"]:
            for h in ["21","M"]:
                p.select_option("#market",m)
                p.select_option("#horizon",h)
                assert p.locator("#plot button").count()==31
                p.locator("#plot button").first.click()
                assert p.locator("#month").input_value()=="0"
                p.select_option("#month","30")
                assert p.locator("#lines tr").count()==10
                assert p.locator("#lines mark").count()==6
                assert p.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                assert not errors,errors
        p.reload()
        assert p.locator("#lines .hi").count()==10
        assert p.locator("#score b").all_text_contents()==["126 / 310","32 / 62","26 / 62"]
        print("OK",width)
        p.close()
    browser.close()
