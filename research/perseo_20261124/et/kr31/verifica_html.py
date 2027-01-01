from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for width in [390,1280]:
        page=browser.new_page(viewport={'width':width,'height':940})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(Path('Perseo_KR39.html').resolve().as_uri(),timeout=90000)
        page.screenshot(path='vista'+str(width)+'.png')
        print(width,errors,page.locator('#cards').inner_text()[:160],flush=True)
        assert not errors and '392' in page.locator('#cards').inner_text()
        page.locator('#chart').click()
        assert 'Variante' in page.locator('#hit').inner_text()
        page.locator('#filter').click()
        assert page.locator('#months tbody tr').count()==4
        page.locator('#filter').click()
        page.locator('#all').click()
        assert page.locator('#months tbody tr').count()==82
        page.locator('#tr').click()
        n=page.evaluate("""() => {
         let n=0;
         for (let m of ['TR','USA','EU']) for(let s of ['c1','c2','v1','v2','s1','s2'])for(let g of data.grps){
           let [v,r]=data.val[m+g+s];if(v.length!==13 || r.length!==13 || r.some(w=>w.length!==82))throw Error('dati');
           for(let k=1;k<13;k++){
           if(!data.summary[m+s+data.rules[k]])throw Error('riepilogo');
           if(g=='FULL'||g=='15B'&&s=='s2'||m=='TR'&&s=='c1'&&k==9){
           $('m').value=m;$('g').value=g;$('s').value=s;$('k').value=k;render();
           if($('tbl').querySelectorAll('tbody tr').length!==13 || $('months').querySelectorAll('tbody tr').length!==36 || document.documentElement.scrollWidth>innerWidth || /NaN|undefined|Infinity/.test(document.body.innerText))throw Error('scheda '+n);}
           n++}
         }return n}""")
        print(width,n);assert n==6696 and not errors
        page.close()
    browser.close()
