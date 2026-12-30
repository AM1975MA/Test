from playwright.sync_api import sync_playwright
from pathlib import Path
import os,itertools
with sync_playwright() as pw:
 kw=dict(args=['--no-sandbox','--disable-gpu'])
 if 'CHROME' in os.environ:kw['executable_path']=os.environ['CHROME']
 b=pw.chromium.launch(**kw)
 for width in [390,1220]:
  p=b.new_page(viewport=dict(width=width,height=920))
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(Path('results/Alfy_01K.html').resolve().as_uri())
  for m,v,h in itertools.product(['USA','TR','EU'],['RESEARCH','STRESS'],['5','21']):
   for k,i in [('market',m),('view',v),('h',h)]:p.select_option('#'+k,i)
   assert p.locator('#note').inner_text().startswith(m+' · '+v+' · '+h)
   assert len(p.locator('#rotation .track').all())==6
   assert not any(w in p.locator('body').inner_text() for w in ['NaN','undefined','null'])
   assert not errors and p.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
   if (m,v,h)==('USA','RESEARCH','5'):
    assert '−0,42' in p.locator('#tiles').inner_text()
    p.screenshot(path='/tmp/K'+str(width)+'.png')
  p.close()
 b.close()
 print('24 screens OK')
