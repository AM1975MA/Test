from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
    for width in [360,960]:
        page=b.new_page(viewport={'width':width,'height':860},locale='it-IT')
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(Path(sys.argv[1]).resolve().as_uri())
        if len(sys.argv)>2:page.screenshot(path=f'{sys.argv[2]}{width}.png')
        for m,det,fp in [('USA',6,5),('EU',0,4),('TR',9,16)]:
            page.locator('nav a[href="#'+m+'"]').click()
            assert page.locator('article:visible').get_attribute('id')==m
            a=page.locator('#'+m)
            assert a.locator('button.hit').count()==det and a.locator('button.false').count()==fp
            assert a.locator('button').count()==58 and a.locator('button[aria-pressed=true]').count()==1
            assert 'Seleziona' not in a.locator('aside').inner_text()
            a.locator('button').last.click()
            assert '2026-10' in a.locator('aside').inner_text()
            assert a.evaluate("""a=>[...a.querySelectorAll('button')].every(b=>{b.click();let t=a.querySelector('aside').innerText;return t.includes(b.getAttribute('aria-label').slice(0,7)) && !t.includes('nan') && !t.includes('undefined')})""")
            assert not page.evaluate('document.documentElement.scrollWidth>window.innerWidth')
        assert not errors,errors
        print(width,'pixels, 174 calendar selections OK')
        page.close()
    b.close()
