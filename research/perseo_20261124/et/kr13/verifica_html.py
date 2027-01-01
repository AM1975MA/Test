from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for width in [390,1280]:
        page=browser.new_page(viewport={'width':width,'height':940})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(Path('Perseo_KR18.html').resolve().as_uri())
        page.screenshot(path='/tmp/KR'+str(width)+'.png')
        print(width,errors,page.locator('#cards').inner_text()[:100],flush=True)
        assert not errors
        page.locator('#chart').click()
        assert '€' in page.locator('#leggi').inner_text()
        n=page.evaluate("""() => {
        let n=0;
        function visit(j){
          if(j===5){render(); if($('table').querySelectorAll('tbody tr').length!==10 || $('freq').querySelectorAll('tbody tr').length!==5 || document.documentElement.scrollWidth>innerWidth || /NaN|undefined|Infinity/.test(document.body.innerText))throw Error('scheda '+n);n++;return}
          let select=document.querySelectorAll('select')[j];for(let o of select.options){select.value=o.value;visit(j+1)}
        } visit(0);return n}""")
        print(width,n);assert n==432 and not errors
        page.close()
    browser.close()
