from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os
with sync_playwright() as t:
    b=t.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=b.new_page(viewport=dict(width=390,height=844))
    err=[];p.on("pageerror",lambda e:err.append(str(e)))
    p.goto(Path(sys.argv[1]).absolute().as_uri())
    assert not err,err
    print(p.locator('#verdict').inner_text(),p.locator('#metrics').inner_text())
    p.screenshot(path='/tmp/t13m.png');assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.click('#filter button:nth-child(2)');assert p.locator('#tb tr').count()==6
    p.click('#markets button:first-child');assert p.locator('#exec').input_value()=='9600' and p.locator('#rule').input_value()=='Progressivo_debole'
    result=p.evaluate("""()=>{let n=0;for(let m of ['TR','USA','EU']){
    init(m); for(let opt of $('entry').options){$('entry').value=opt.value;rules();for(let method of $('rule').options){$('rule').value=method.value;execs();for(let ex of $('exec').options)for(let scenario of ['c1','c2','s1','s2']){
    $('exec').value=ex.value;$('sc').value=scenario;draw(); n++;
    if(document.querySelectorAll('#tb tr').length!=22||document.querySelectorAll('#scenarios tr').length!==4||/undefined|NaN|Infinity/.test(document.querySelector('main').textContent)||document.querySelectorAll('.cell').length!==22)throw Error(key())
    }}}}return n}""")
    print(result,err);assert result==1848 and not err
    p.set_viewport_size(dict(width=1260,height=1000));p.reload();p.screenshot(path='/tmp/t13d.png')
    b.close()
