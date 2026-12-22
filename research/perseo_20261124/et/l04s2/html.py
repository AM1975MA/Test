from pathlib import Path
import pandas as pd, subprocess, re,json
s=Path('s2')
md=(s/'README.md').read_text().split('\n',1)[1]
md=re.sub(r'^## (\d) · (.*)$',r'## \1 · \2 {#p\1}',md,flags=re.M)
body=subprocess.check_output(['pandoc','-f','markdown','-t','html5','--wrap=none'],input=md.encode()).decode()
body=body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
d=pd.read_csv(s/'catalog.csv').merge(pd.read_csv(s/'diagnosi.csv'),on=['m','group'])
labels=['Catalogo idoneo','Universo comune','A2 alta, ORIG alta','A2 alta, ORIG bassa','A2 bassa, ORIG alta','A2 bassa, ORIG bassa']
for item in ['A2','A0','ORIG','A2 e ORIG','B','Volatilità']:
    labels.extend([item+' · decile',item+' · primi 10'])
labels+=['ORIG prima del filtro','Rappresentanti · primi 10','U109','F7','Riordino R','Riordino R scalato']
assert len(labels)==d.group.nunique()==24
opts=''.join('<option value="'+g+'"'+(' selected' if g=='F7' else '')+'>'+l+'</option>' for g,l in zip(d.group.unique(),labels))
box="""<div id="demo"><small>CATALOGO COMPLETO　/　2024–2026</small><h3>Quali movimenti riconosce R?</h3>
<div class="seg"><label>Mercato<br><select id="area"><option>TR</option><option>EU</option><option>USA</option></select></label>
<label>Selezione<br><select id="pick">"""+opts+"""</select></label></div>
<div aria-live="polite"><div class="grid"><div><b id="a">48,48%</b>BA sugli estremi</div><div><b id="b">6 / 33</b>Rialzi corretti</div><div><b id="c">11 / 13</b>Ribassi corretti</div></div>
<p id="info">46 estremi su 66 esiti disponibili. 68 selezioni.</p>
<div class="bar"><i id="bar" style="width:69.7%"></i></div><p id="desc">Il 69,70% degli esiti osservabili è estremo.</p></div><p>La BA pondera date e famiglie. Le frazioni contano le singole linee.</p></div>
<script>const rows="""+d.to_json(orient='records')+""";
const el=id=>document.getElementById(id);
const fmt=x=>x==null?'n.d.':x.toLocaleString('it-IT',{minimumFractionDigits:2,maximumFractionDigits:2})+'%';
function refresh(){
 const z=rows.find(r=>r.m===el('area').value && r.group===el('pick').value);
 el('a').textContent=fmt(z.BA); el('b').textContent=z.tp+' / '+z.rise;el('c').textContent=z.tn+' / '+z.down;
 el('info').textContent=z.ext+' estremi su '+z.obs+' esiti disponibili. '+z.n+' selezioni.';
 el('bar').style.width=z.incidence+'%';
 el('desc').textContent='Incidenza degli estremi '+fmt(z.incidence)+'. Entrambi i versi in '+z.both+' rinnovi su 34.';
}
el('area').onchange=el('pick').onchange=refresh;refresh()</script>"""
assert body.count('<table>')==6 and 'id="p1"' in body
page=(s/'stile.html').read_text()+body.replace('<h2 id="p1">',box+'<h2 id="p1">')+'</main><footer>Perseo ETF · L04S2 · Ricerca storica · Nessuna modifica operativa</footer></html>'
Path('/mnt/data/Perseo_L04S2.html').write_text(page)
