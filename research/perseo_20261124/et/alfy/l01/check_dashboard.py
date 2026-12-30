from playwright.sync_api import sync_playwright
from pathlib import Path
from itertools import product
import os
with sync_playwright() as pw:
 exe=os.getenv('CHROME')
 b=pw.chromium.launch(executable_path=exe or None,args=['--no-sandbox','--disable-gpu'])
 for width in [390,1220]:
  p=b.new_page(viewport=dict(width=width,height=920))
  err=[];p.on('pageerror',lambda e:err.append(str(e)))
  p.goto(Path('results/Alfy_01L.html').resolve().as_uri())
  for m,v,h in product(['USA','EU','TR'],['RESEARCH','STRESS'],['5','21']):
   for k,x in zip('mvh',(m,v,h)):p.select_option('#'+k,x)
   s=p.locator('#out').inner_text()
   assert (m+' · '+v) in s and (('successive' in s)==(h=='21'))
   assert not any(w in s for w in ['NaN','undefined','null'])
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
   assert len(p.locator('.tiles article').all())==4 and not err
  p.close()
 b.close()
 print('24 layouts OK')
