from pathlib import Path
import subprocess,re,html
def render(s):
 return subprocess.run(['pandoc','-f','gfm','-t','html5','--wrap=none'],input=s,text=True,capture_output=True,check=True).stdout
d=Path('sc');md=(d/'README.md').read_text().split('[Letteratura e ipotesi]')[0]
body=render(md);src=render((d/'FONTI.md').read_text().replace('# Studi e ipotesi per L04SC1','## Studi e ipotesi'))
base='https://github.com/AM1975MA/Test/blob/'
links=[('Piano iniziale','3ec57ccf56a4f24d2f145908462c1abeb374fd51','PIANO.md'),('Blocco','844a948c70d710a4b556a1a72eb6265d981fbcb6','BLOCCO.md'),('Piano B','8dbeabcce49ed59696bb2f4618069d7799430471','PIANO_B.md'),('Piano C','bbd67bd8ddd509ba72686cfcb97290817bb6ec66','PIANO_C.md'),('Prova principale','9948bc3753fbf6851db9e3bff487a556b2afeea5','summary.csv'),('Estensioni','47c14bbe2688e213e322a4cb2ca6a8390c2304ec','cover.csv')]
refs=' · '.join(f'<a href="{base}{sha}/research/perseo_20261124/et/l04sc1/{file}">{label}</a>' for label,sha,file in links)
def bars():
 a='<figure><figcaption>Vantaggio di OR rispetto a R per anno sul catalogo TR</figcaption>'
 for year,x in [('2024',1.51),('2025',7.82),('2026¹',.40)]:
    a+=f'<div class="bar"><span>{year}</span><div><i style="width:{x/8*100:.3f}%"></i></div><b>+{x:.2f} pp</b></div>'.replace(f'+{x:.2f}',f'+{x:.2f}'.replace('.',','))
 return a+'<small>¹ Fino a ottobre. Solo movimenti di almeno il 3% in valore assoluto.</small></figure>'
body=body.replace('<p><strong>Senza il 2025',bars()+'<p><strong>Senza il 2025')
body=re.sub('<colgroup>.*?</colgroup>','',body,flags=re.S).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
page="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ETF · Il segno a 20 sedute</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f7;color:#152f43;font:17px/1.53 system-ui,sans-serif}
main{max-width:920px;margin:auto;background:white;padding:clamp(16px,5vw,55px)}header{color:#026d69;font-weight:700;font-size:13px;letter-spacing:1px;border-bottom:3px solid #0a8279;padding-bottom:15px}h1,h2{line-height:1.13;text-wrap:balance;letter-spacing:-.03em}h1{font-size:clamp(32px,5vw,51px);margin:.68em 0}h2{font-size:clamp(23px,3vw,30px);margin:1.6em 0 .7em}h1+p{font-size:1.13em}strong{color:#0e5153}a{color:#006966;text-underline-offset:3px;overflow-wrap:anywhere}
.scroll{overflow:auto}table{border-collapse:collapse;font-variant-numeric:tabular-nums;width:100%;font-size:15px}td,th{padding:10px 12px;border-bottom:1px solid #d6e0e2}th{background:#113449;color:white;text-align:left}td:not(:first-child){white-space:nowrap}tr:nth-child(even){background:#f1f7f6}
figure{margin:25px 0;background:#eef7f6;padding:20px;border-radius:8px}figcaption,summary{font-weight:bold}figcaption{margin-bottom:16px}.bar{display:grid;grid-template-columns:52px 1fr 85px;align-items:center;margin-bottom:12px;font-size:15px}.bar div{background:#dce7e7}.bar i{display:block;height:16px;background:#00786f}.bar b{text-align:right}small{color:#43586b}summary{cursor:pointer}details,footer{margin-top:24px;border-top:1px solid #b5c9cc;padding-top:20px}li{margin-bottom:12px}footer{font-size:14px}
@media(max-width:550px){body{font-size:16px}td,th{padding:8px 6px;font-size:13px}figure{padding:13px}td:first-child{min-width:100px}}@media print{body{font-size:11pt}main{padding:0}figure,table,tr,h2{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}}
</style><main><header>PERSEO ETF　/　L04SC1　 ·　23 DICEMBRE 2026</header>"""+body+'<details><summary>Ricerca SciSpace e 11 riferimenti</summary>'+src+'</details><footer>'+refs+'</footer></main></html>'
Path('Perseo_L04SC1.html').write_text(page)
