from pathlib import Path
import pandas as pd, subprocess, re
s=Path('s3')
md=(s/'README.md').read_text().split('\n',1)[1]
md=re.sub(r'^## (\d) · (.*)$',r'## \1 · \2 {#p\1}',md,flags=re.M)
body=subprocess.check_output(['pandoc','-f','markdown','-t','html5','--wrap=none'],input=md.encode()).decode()
body=body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
d=pd.read_csv(s/'catalog.csv')
t=pd.read_csv(s/'models.csv').query("system=='MSR' and model=='S'")[['m','g','BA']].rename(columns={'BA':'onlyS'})
d=d.merge(t)
assert len(d)==21
labels=['Catalogo idoneo','Idonei con rango','ORIG · decile','ORIG · primi 10','L03 A2 · decile','F7 · titolari','Senza i 9 riferimenti']
opts=''.join('<option value="'+g+'">'+l+'</option>' for g,l in zip(d.g.unique(),labels))
box="""<div id="demo"><small>CONTRIBUTO IN PUNTI DI ACCURATEZZA BILANCIATA</small><h3>Che cosa aggiunge ciascun segnale?</h3>
<div class="seg"><label>Mercato<br><select id="area"><option>TR</option><option>EU</option><option>USA</option></select></label>
<label>Selezione<br><select id="pick">"""+opts+"""</select></label></div><div aria-live="polite">
<div id="bars"></div>
<div class="grid"><div><b id="a">48,22%</b>Modello completo</div><div><b id="b">54,79%</b>Solo settore</div><div><b id="c">55,49%</b>Residuo originale</div></div>
<p id="info">12.957 movimenti forti.</p></div><p>I contributi si sommano alla base del 50%. La linea centrale delle barre indica zero. La soglia del modello è la frequenza stimata sui dati precedenti.</p></div>
<script>const rows="""+d.to_json(orient='records')+""";
const el=id=>document.getElementById(id);
const fmt=x=>x.toLocaleString('it-IT',{minimumFractionDigits:2,maximumFractionDigits:2});
const span=Math.ceil(Math.max(...rows.flatMap(r=>[r.M,r.S,r.R].map(Math.abs))));
function render(){
 const z=rows.find(r=>r.m===el('area').value && r.g===el('pick').value);
 el('a').textContent=fmt(z.BA)+'%'; el('b').textContent=fmt(z.onlyS)+'%';el('c').textContent=fmt(z.BA_Rold)+'%';
 el('info').textContent=z.ext.toLocaleString('it-IT')+' movimenti forti su '+z.valid.toLocaleString('it-IT')+' esiti osservabili. '+z.rise.toLocaleString('it-IT')+' rialzi e '+(z.ext-z.rise).toLocaleString('it-IT')+' ribassi.';
 el('bars').innerHTML=['M','S','R'].map((k,i)=>{const a=z[k],w=Math.abs(a)*50/span;
 return '<div class="turn"><span>'+['Mercato','Settore','Residuo'][i]+'</span><div class="axis"><i style="left:'+(a<0?50-w:50)+'%;width:'+w+'%;background:'+(a<0?'#ab452a':'#007461')+'"></i></div><b>'+(a>0?'+':'')+fmt(a)+'</b></div>'}).join('');
}
el('area').onchange=el('pick').onchange=render;render()</script>"""
assert body.count('<table>')==5 and 'id="p1"' in body
page=(s/'stile.html').read_text()+body.replace('<h2 id="p1">',box+'<h2 id="p1">')+'</main><footer>Perseo ETF · L04S3 · Ricerca storica · Nessuna modifica operativa</footer></html>'
Path('/mnt/data/Perseo_L04S3.html').write_text(page)
