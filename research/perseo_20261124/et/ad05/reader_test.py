"""Optional browser QA. Set CHROME to an installed Chromium executable."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--no-sandbox'])
    for width in [360,1080]:
        p=browser.new_page(viewport=dict(width=width,height=820))
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto(Path('Perseo_AD05_Recupero.html').resolve().as_uri())
        if os.environ.get('SNAP'):p.screenshot(path='/tmp/check%d.png'%width)
        for m,num in [('USA',11),('EU',4),('TR',26)]:
            p.get_by_role('button',name=m,exact=True).click()
            assert p.locator('#episode option').count()==num
            assert p.locator('#metrics tr').count()==6
            assert p.locator('#results tr').count()==7
            for y in ['2022','2024']:
                p.select_option('#year',y)
                for sc in ['base','cost','lag','joint','intere','no_primo_stop']:
                    p.select_option('#sc',sc)
                    assert 'NaN' not in p.inner_text('body')
                    assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
            for i in range(num):
                p.select_option('#episode',str(i))
                assert p.locator('#single tbody tr').count()==4
                assert 'NaN' not in p.inner_text('#single')
            if m=='TR':assert '4,13' in p.inner_text('#single')
        assert not errors,errors
        print(width,'px | 3 markets, 36 account views, 41 episodes OK')
        p.close()
    browser.close()
