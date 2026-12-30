from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/tmp/hbrowser/chrome'),args=['--no-sandbox','--disable-gpu'])
 for width in [390,1220]:
  s=browser.new_page(viewport=dict(width=width,height=820))
  errors=[]
  s.on('pageerror',lambda e:errors.append(str(e)))
  s.goto(Path('results/Alfy_01I.html').resolve().as_uri())
  s.screenshot(path='/tmp/i'+str(width)+'.png')
  for m in ['USA','TR','EU']:
   s.select_option('#m',m)
   for h in ['5','21']:
    s.select_option('#h',h)
    for v in ['RESEARCH','STRESS']:
     s.select_option('#v',v)
     for b in (['screen_',''] if m=='USA' else ['']):
      if m=='USA':s.select_option('#b',b)
      assert len(s.query_selector_all('#variants tbody tr'))==17 and len(s.query_selector_all('#bars .row'))==10
      assert not s.evaluate('document.body.scrollWidth>window.innerWidth')
      assert not any(w in s.inner_text('body') for w in ['NaN','undefined','Infinity'])
      assert not errors,errors
  print(width,'16 cases OK')
  s.close()
 browser.close()
