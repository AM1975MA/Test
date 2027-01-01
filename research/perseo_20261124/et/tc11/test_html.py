from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    p=b.new_page(viewport=dict(width=390,height=844))
    err=[];p.on('pageerror',lambda e:err.append(str(e)))
    p.goto(Path(sys.argv[1]).absolute().as_uri())
    assert not err,err
    p.screenshot(path='/tmp/t11mob.png')
    result=p.evaluate("""()=>{let n=0;for(let m of ['TR','USA','EU']){
    $('market').value=m;area();for(let opt of $('rule').options)for(let sc of ['c1','c2','s1','s2']){
    $('rule').value=opt.value;$('scenario').value=sc;draw(); n++;
    if(document.querySelectorAll('#timeline tbody tr').length!=22||document.querySelectorAll('polyline').length!=3||/undefined|NaN|Infinity/.test(document.body.innerText)||document.body.scrollWidth>innerWidth)throw Error('controllo '+m+opt.value+sc)
    }}return n}""")
    print(result,err);assert result==348 and not err
    p.set_viewport_size(dict(width=1250,height=980));p.reload();p.screenshot(path='/tmp/t11desk.png')
    for m in ['TR','USA','EU']:
        p.select_option('#market',m)
        for v in ['cambi','forti','ordinari','tutti']:
            p.click(f'button[data-v="{v}"]')
            print(m,v,p.locator('#timeline tbody tr').count())
    b.close()
