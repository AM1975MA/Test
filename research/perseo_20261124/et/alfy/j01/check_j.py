from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/tmp/hbrowser/chrome'),args=['--no-sandbox','--disable-gpu'])
 for width in [390,1220]:
  s=b.new_page(viewport=dict(width=width,height=890))
  errors=[];s.on('pageerror',lambda e:errors.append(str(e)))
  s.goto(Path('results/Alfy_01J.html').resolve().as_uri())
  s.screenshot(path='/tmp/alfyj'+str(width)+'.png')
  n=s.evaluate("""() => {
   let count=0;
   for (let m of ['USA','EU','TR']) for (let v of ['RESEARCH','STRESS']) for (let h of [5,21]) for (let p of ['all','before2026','2026']) for (let sample of ['all','top10','momentum']){
    for (let [k,x] of Object.entries({m,v,h,p,sample}))el(k).value=x;
    el('sample').dispatchEvent(new Event('change'));
    if(document.documentElement.scrollWidth>innerWidth||/undefined|NaN|Infinity/.test(document.body.innerText)||document.querySelectorAll('#quotes tbody tr').length<2)throw new Error('render')
    count++;
   }
   return count;
  }""")
  assert n==108 and not errors,errors
  print(width,n,'OK')
 b.close()
