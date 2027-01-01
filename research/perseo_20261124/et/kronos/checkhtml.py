import os
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for width in [390,1280]:
        page=browser.new_page(viewport={'width':width,'height':910})
        page.goto(Path('Perseo_Kronos.html').resolve().as_uri())
        assert page.locator("section:visible").count()==12
        assert page.evaluate('document.documentElement.scrollWidth')<=width
        page.select_option('#market','EU')
        page.select_option('#horizon','21')
        page.select_option('#period','pubblicati')
        assert page.locator('section:visible').count()==1
        assert page.locator('section:visible h3').inner_text()=='EU · 21 sedute'
        assert page.locator('section:visible tr.k').count()==2
        print(width,page.locator("section:visible tr.k").first.inner_text())
        page.close()
    browser.close()
