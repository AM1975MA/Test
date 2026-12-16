from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
 for width in [360,960]:
  page=b.new_page(viewport={'width':width,'height':880},locale='it-IT')
  errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(Path('Perseo_AD03_Secondo_ETF.html').resolve().as_uri())
  for m,k,bc in [('USA',6,8),('EU',4,13),('TR',2,21)]:
   page.locator(f'[data-m={m}]').click()
   page.select_option('#which','prud')
   assert page.locator('details').count()==k
   page.select_option('#subset','loss')
   page.select_option('#which','cash')
   assert page.locator('details').count()==bc
   page.select_option('#which','all')
   assert page.locator('details').count()==58
   page.locator('summary').first.click()
   for sc in ['base','joint','lag','intere','cost','no_primo_stop']:
    page.select_option('#scenario',sc)
    assert page.locator('#ledger tbody tr').count()==8
   assert not page.evaluate('document.documentElement.scrollWidth>window.innerWidth')
   assert 'NaN' not in page.locator('body').inner_text()
  assert not errors,errors
  print(width,'OK')
 b.close()
