from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox','--disable-gpu'])
 for width in [390,1220]:
  p=b.new_page(viewport=dict(width=width,height=920))
  err=[];p.on('pageerror',lambda e:err.append(str(e)))
  p.goto(Path('results/Alfy_01M.html').resolve().as_uri())
  for h in ('5','21'):
   for s in ('original','replica','pooled'):
    p.select_option('#h',h);p.select_option('#s',s)
    txt=p.locator('#out').inner_text()
    assert h+' sedute' in txt and all(z not in txt for z in ('NaN','undefined','null'))
    assert p.locator('.bad').count()==int((h=='5')==(s=='original'))
    assert not err and p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert p.locator('#coverage tr').count()==3
  p.close()
 b.close()
 print('12 layouts OK')
