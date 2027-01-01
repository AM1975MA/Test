from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for width in [390,1280]:
        page=browser.new_page(viewport={'width':width,'height':940})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(Path('Perseo_KR30.html').resolve().as_uri())
        page.screenshot(path='/tmp/KR30_'+str(width)+'.png')
        print(width,errors,page.locator('#cards').inner_text()[:100],flush=True)
        assert not errors
        page.locator('#chart').click()
        assert 'Variante' in page.locator('#hit').inner_text()
        page.locator('#filter').click()
        assert page.locator('#months tbody tr').count()==2
        page.locator('#filter').click()
        n=page.evaluate("""() => {
        let n=0;
        function visit(j){
          if(j===4){render(); if($('all').querySelectorAll('tbody tr').length!==37 || $('months').querySelectorAll('tbody tr').length!==22 || document.documentElement.scrollWidth>innerWidth || /NaN|undefined|Infinity/.test(document.body.innerText))throw Error('scheda '+n);n++;return}
          let select=document.querySelectorAll('select')[j];for(let o of select.options){select.value=o.value;visit(j+1)}
        } visit(0);return n}""")
        print(width,n);assert n==864 and not errors
        page.close()
    browser.close()
