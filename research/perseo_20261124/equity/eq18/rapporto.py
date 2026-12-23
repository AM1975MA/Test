from pathlib import Path
import markdown2,zipfile,hashlib
from bs4 import BeautifulSoup
R=Path('eq18');T=Path('tmp18');out=Path('..')
md=(R/'README.md').read_text()
content=markdown2.markdown(md,extras=['tables'])
style="""*{box-sizing:border-box}body{margin:0;color:#1b3245;font:17px/1.58 system-ui,sans-serif;background:#f3f5f6}main{max-width:980px;margin:auto;background:white;padding:clamp(16px,5vw,64px)}header{color:#17665f;font-size:13px;font-weight:750;letter-spacing:.11em;border-top:5px solid #17665f;padding-top:16px}h1{font-size:clamp(30px,5vw,46px);letter-spacing:-.04em;line-height:1.13}h2{font-size:1.5em;margin:42px 0 16px;border-top:1px solid #c9d6d6;padding-top:22px;line-height:1.24}h3{margin:28px 0 8px}a{color:#096d65}div{overflow:auto}table{border-collapse:collapse;font-size:.88em;width:100%;margin:12px 0}td,th{padding:10px 12px;border-bottom:1px solid #dfe6e9;text-align:left}th{background:#163b50;color:white}tbody tr:nth-child(even){background:#f2f7f7}h1+p{border-left:4px solid #178578;background:#e8f5f1;padding:18px}h1+p+p{font-size:.84em;color:#567}nav a{font-size:.88em;display:inline-block;margin-right:20px}footer{margin-top:32px;color:#527;font-size:.8em}@media(max-width:600px){body{font-size:16px}td,th{padding:7px}}@media print{body{font-size:10pt}main{padding:0}table,tr{break-inside:avoid}h2,h3{break-after:avoid}div{overflow:visible}nav{display:none}}"""
soup=BeautifulSoup(content,'html.parser')
for i,h in enumerate(soup.select('h2')):h['id']='s'+str(i)
for table in soup.select('table'):table.wrap(soup.new_tag('div'))
assert len(soup.select('table'))==5 and len(soup.select('h2'))==4
html='<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · EQ18</title><style>'+style+'</style><main><header>PERSEO ETF　/　VERIFICA STORICA　/　EQ18</header><nav>'+''.join('<a href="#s'+str(i)+'">'+s+'</a>' for i,s in enumerate(['Prezzi','Vuoti','Conti','Fonti']))+'</nav>'+str(soup)+'<footer>Ricerca storica · Nessuna operazione reale</footer></main></html>'
(out/'Perseo_EQ18.html').write_text(html)
private=[f for f in T.glob('*.csv*') if f.is_file()]+list((T/'fonti').glob('*'))
(R/'privati.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in sorted(private)))
z=out/'Perseo_EQ18_verifica.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as a:
 for f in sorted(private+[f for f in R.iterdir() if f.is_file()]):a.write(f)
 a.write(out/'Perseo_EQ18.html','Perseo_EQ18.html')
with zipfile.ZipFile(z) as a:assert a.testzip() is None
print(z.stat().st_size,len(private))
