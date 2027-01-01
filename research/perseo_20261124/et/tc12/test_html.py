from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os
with sync_playwright() as t:
    b=t.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport=dict(width=390,height=844))
    err=[];p.on("pageerror",lambda e:err.append(str(e)))
    p.goto(Path(sys.argv[1]).absolute().as_uri())
    assert not err,err
    p.screenshot(path='/tmp/t12m.png');assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.click('#grid9 button[data-key="F_PC/D05"]');assert p.locator('#methodSel').input_value()=='F_PC/D05'
    result=p.evaluate("""()=>{let n=0;for(let m of ['TR','USA','EU']){
    $('market').value=m;init();for(let opt of $('methodSel').options)for(let scenario of ['c1','c2','s1','s2']){
    $('methodSel').value=opt.value;$('sc').value=scenario;draw(); n++;
    if(document.querySelectorAll('#timeline tbody tr').length!=22||document.querySelectorAll('polyline').length<2||/undefined|NaN|Infinity/.test(document.querySelector('body>main').textContent)||document.querySelectorAll('#grid9 button').length!==9)throw Error('controllo '+m+opt.value+scenario)
    }}return n}""")
    print(result,err);assert result==1404 and not err
    p.set_viewport_size(dict(width=1260,height=1000));p.reload();p.screenshot(path='/tmp/t12d.png')
    for m in ['TR','USA','EU']:
        p.select_option('#market',m)
        for v in ['Cambi','Ordinari','Al +5%' if m=='EU' else 'Picchi','Tutti']:
            p.click(f'button[data-filter="{v}"]')
            print(m,v,p.locator('#timeline tbody tr').count())
        p.click('#compare button[data-key="ZV"]');assert p.locator('#methodSel').input_value()=='ZV'
    b.close()
