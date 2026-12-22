from pathlib import Path
import pandas as pd, subprocess, re
s=Path('s4')
md=(s/'README.md').read_text().split('\n',1)[1]
md=re.sub(r'^## (\d) · (.*)$',r'## \1 · \2 {#p\1}',md,flags=re.M)
body=subprocess.check_output(['pandoc','-f','markdown','-t','html5','--wrap=none'],input=md.encode()).decode()
body=body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
d=pd.read_csv(s/'summary.csv')[['m','g','method','ext','stable','false','reversed','hit','both_right','F','T','BA','precision','ext_pairs']]
assert len(d)==162
def options(pairs,which):
    return ''.join('<option value="'+k+'"'+(' selected' if k==which else '')+'>'+v+'</option>' for k,v in pairs)
areas=[(m,m) for m in ['TR','USA','EU']]
groups=list(zip(['A2_dec','cat','common','O_dec','O_10','F7'],['L03 A2 · decile','Catalogo','Idonei con rango','ORIG · decile','ORIG · primi 10','Titolari F7']))
methods=list(zip(['S','R','B','H10','H20','H30','C','S20','R20'],['Settore','Residuo originale','Media semplice','Media ±0,10','Media ±0,20','Media ±0,30','Consenso','Settore ±0,20','Residuo ±0,20']))
box="""<div id="demo"><small>ESPLORA I NOVE MODELLI A COPERTURA PIENA</small><h3>Quanti cambi si evitano e quanti si perdono?</h3>
<div class="seg">"""
for title,key,pairs,default in [('Mercato','area',areas,'TR'),('Selezione','pick',groups,'A2_dec'),('Riferimento','base',methods,'B'),('Confronto','alt',methods,'H20')]:
    box+='<label>'+title+'<br><select id="'+key+'">'+options(pairs,default)+'</select></label>'
box+="""</div><div aria-live="polite"><div id="bars"></div>
<p id="info">1.436 coppie di estremi nella selezione TR A2.</p><p id="count"></p></div><p>Le barre vanno da 0 a 100%. Per i falsi cambi è preferibile un valore basso. Il trattino indica un denominatore nullo. Le tabelle successive riportano i confronti fissi.</p></div>
<script>const rows="""+d.to_json(orient='records')+""";
const el=id=>document.getElementById(id);
const fmt=x=>x==null?'–':x.toLocaleString('it-IT',{minimumFractionDigits:2,maximumFractionDigits:2})+'%';
function render(){
 const pair=['base','alt'].map(id=>rows.find(r=>r.m===el('area').value && r.g===el('pick').value && r.method===el(id).value));
 const [a,b]=pair;
 el('bars').innerHTML=[['BA','Accuratezza bilanciata del segno'],['F','Falsi cambi a verso invariato'],['T','Cambi sulle inversioni vere'],['precision','Inversioni vere fra i cambi segnalati']].map(([key,title])=>'<section class="stat"><strong>'+title+'</strong>'+pair.map(r=>'<div>'+r.method+'<span><i style="width:'+(r[key]??0)+'%"></i></span><b>'+fmt(r[key])+'</b></div>').join('')+'</section>').join('');
 el('info').textContent=a.ext+' estremi e '+a.ext_pairs+' coppie valutabili. Falsi cambi da '+a.false+' a '+b.false+' su '+a.stable+' coppie stabili.';
 el('count').textContent='Su '+a.reversed+' inversioni vere, quelle con entrambi i segni corretti passano da '+a.both_right+' a '+b.both_right+'.'+(a.ext_pairs<30?' Pochi casi per giudicare la stabilità.':'');
}
for(let id of ['area','pick','base','alt'])el(id).onchange=render;render()</script>"""
assert body.count('<table>')==6 and 'id="p1"' in body
page=(s/'stile.html').read_text()+body.replace('<h2 id="p1">',box+'<h2 id="p1">')+'</main><footer>Perseo ETF · L04S4 · Ricerca storica · Nessuna modifica operativa</footer></html>'
Path('/mnt/data/Perseo_L04S4.html').write_text(page)
