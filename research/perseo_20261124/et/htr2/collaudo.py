"""Collaudo locale in memoria, solo dati artificiali. Python e Playwright con Chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from tempfile import TemporaryDirectory
import json,shutil,os
with sync_playwright() as pw,TemporaryDirectory() as tmp:
 b=pw.chromium.launch(executable_path=os.getenv("BROWSER_BIN") or shutil.which("chromium"),args=['--no-sandbox'])
 for width in [390,1280]:
  p=b.new_page(viewport=dict(width=width,height=920))
  requests=[];errors=[]
  p.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('file:','blob:')) else None)
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.goto(Path('Registro_TR_HTR2.html').resolve().as_uri())
  assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
  assert p.locator('#rows tr').count()==0
  def put(**kw):
   for name,s in kw.items():
    field=p.locator('[name='+name+']')
    if name in ['modo','stato','lato']:field.select_option(s)
    else:field.fill(s)
  def append(n):
   p.locator('form button.go').click()
   assert p.locator('#rows tr').count()==n,p.locator('#info').inner_text()
  def resume(time,kind):
   p.locator('#rows button').first.click()
   put(ora='2027-01-08T'+time,stato=kind)
  put(id='SINT-1',regola='TEST',strumento='ARTIFICIALE',prevista='10',piano='2027-01-08T10:00',ora='2027-01-08T09:00',fonte='prova')
  append(0);put(ora='2027-01-08T10:00');append(1)
  resume('10:01','Dato assente');put(eseguita='0');append(1);put(eseguita='');append(2)
  resume('10:02','Quotazione');put(denaro='3',lettera='2',quotazione='test');append(2)
  put(lettera='4',qdenaro='2');append(3)
  resume('10:03','Documento TR');put(eseguita='0');append(3);put(prova='documento fittizio');append(4)
  resume('10:04','Documento TR');put(prova='test',eseguita='11',medio='3');append(4);put(eseguita='3');append(5)
  resume('10:05','Simulazione');put(eseguita='7',medio='3',prova='test');append(5)
  put(stato='Documento TR',eseguita='2');append(5);put(eseguita='10');append(6)
  assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
  for kind in ['csv','json']:
   path=Path(tmp)/('test.'+kind)
   with p.expect_download() as e:p.locator('#'+kind).click()
   e.value.save_as(path)
   if kind=='csv':assert len(path.read_text().splitlines())==7
  items=json.loads(path.read_text())['righe']
  assert [i['residua'] for i in items]==['','','','10','7','0']
  p.reload();assert p.locator('#rows tr').count()==0
  p.locator('#file').set_input_files(path);p.wait_for_function("document.querySelectorAll('#rows tr').length===6")
  p.locator('#file').set_input_files(path);p.wait_for_function("document.querySelector('#info').textContent.includes('annullata')")
  assert p.locator('#rows tr').count()==6
  assert not errors and not requests,(errors,requests)
  print(width,'OK');p.close()
 b.close()
