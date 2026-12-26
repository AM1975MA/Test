from pathlib import Path
import numpy as np,pandas as pd,subprocess,json
p=Path('W08')
html=subprocess.check_output(['pandoc','-f','gfm','-t','html5',str(p/'README.md')],text=True)
a=np.load(p/'nav.npz')
data={}
for m in ('TR','USA','EU'):
 dt=pd.DatetimeIndex(a[m+'_date'])
 ii=np.where(~dt.to_period('M').duplicated())[0]
 for k in ('E0414','S11'):
  data[m+k]=[a[m+'_'+k+'_'+v][ii].round(6).tolist() for v in ('base','tutto_1','tutto_2')]
style="""<meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo W08 · Il costo di una seduta</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:920px;padding:24px;color:#172e43;font:17px/1.56 system-ui;background:#fcfcfa}header{font-weight:750;letter-spacing:2px;color:#087664;border-bottom:3px solid;padding:7px 0;font-size:13px}h1{font-size:clamp(29px,4.4vw,47px);letter-spacing:-.04em;line-height:1.12;margin-bottom:.3em}h2{font-size:24px;line-height:1.2;letter-spacing:-.02em;margin-top:1.6em;border-top:1px solid #b7c8cd;padding-top:1.15em}h1+p,small{font-size:14px;color:#526373}select{font:inherit;border:1px solid #b9c9cd;background:white;padding:7px;border-radius:6px;color:inherit}section{margin:24px 0;background:#eef5f5;padding:16px;border-radius:10px}nav{display:flex;flex-wrap:wrap;gap:6px}svg{display:block;width:100%;margin:12px auto}aside{display:flex;flex-wrap:wrap;justify-content:space-between;font-size:15px;font-weight:bold}table{border-collapse:collapse;width:100%;font-size:15px;white-space:nowrap;font-variant-numeric:tabular-nums}th,td{padding:9px 10px;border-bottom:1px solid #cdd8dd}th{background:#183249;color:#fff}tr:nth-child(even){background:#edf4f4}div{overflow-x:auto}li{margin-bottom:14px}a{color:#006d63}code{overflow-wrap:anywhere}footer{margin-top:30px;font-size:14px}@media(max-width:600px){body{padding:15px;font-size:16px}select,aside{font-size:14px}section{padding:10px}}@media print{body{font-size:11pt}section,table,h2{break-inside:avoid}h2{break-after:avoid}}
</style><header>PERSEO &nbsp; / &nbsp; ETF &nbsp; · &nbsp; W08</header>"""
chart="""<section><nav><select aria-label="Area" id="area"><option>TR</option><option>USA</option><option>EU</option></select><select id="mod" aria-label="Modello"><option>E0414</option><option>S11</option></select><select id="span" aria-label="Periodo"><option value="34">Dal 2024</option><option value="82">Dal 2020</option></select></nav>
<svg viewBox="0 0 680 286" role="img" aria-label="Confronto del patrimonio mensile indicizzato a 100"></svg><aside></aside>
<small>Valore finale per 100 iniziali. Punti mensili alla prima apertura. L’ultimo punto è il 2 novembre 2026.</small></section>
<script>
const d=DATA, el=t=>document.querySelector(t), colors=['#036d60','#a34417','#4853a2'];
function draw(){
let n=+el('#span').value,s=d[el('#area').value+el('#mod').value].map(a=>a.slice(-n-1).map(v=>100*v/a.at(-n-1))),max=Math.ceil(Math.max(...s.flat())/100)*100;
let x=i=>62+600*i/n,y=v=>244-220*v/max;
let str='<g font-size="21" fill="#435a6e">';
for(let i=0;i<5;i++){let b=max*i/4;str+='<path stroke="#b9cbd0" d="M62 '+y(b)+'h600"/><text x="54" text-anchor="end" y="'+(y(b)+6)+'">'+b+'</text>'}
for(let j=0;j<n;j+=12)str+='<text x="'+x(j)+'" y="273" text-anchor="middle">'+(2020+(82-n+j)/12)+'</text>';
str+='</g>';let legend='';
s.forEach((v,i)=>{str+='<polyline stroke-width="3.5" stroke="'+colors[i]+'" fill="none" points="'+v.map((a,b)=>x(b)+','+y(a)).join(' ')+'"/>';legend+='<span style="color:'+colors[i]+'">'+['Base','+1 seduta','+2 sedute'][i]+' &nbsp;'+v.at(-1).toFixed(1).replace('.',',')+'</span>'});
el('svg').innerHTML=str;el('aside').innerHTML=legend}
document.querySelectorAll('select').forEach(t=>t.onchange=draw);draw()
</script>""".replace('DATA',json.dumps(data))
html=html.replace('<table>','<div><table>').replace('</table>','</table></div>')
i=html.index('<h2')
Path('Perseo_W08.html').write_text('<!doctype html><html lang="it">'+style+html[:i]+chart+html[i:]+'''<footer><a href="https://github.com/AM1975MA/Test/blob/fc2dbfdac911d6bc79498d06c7860467a860b33f/research/perseo_20261124/et/w08/PIANO.md">Piano iniziale</a> · <a href="https://github.com/AM1975MA/Test/blob/bcb2cdb6b2f05e86e5452bbdd1e542f0c3974b3b/research/perseo_20261124/et/w08/DIAGNOSI.md">Verifica aggiuntiva degli stop</a></footer></html>''')
