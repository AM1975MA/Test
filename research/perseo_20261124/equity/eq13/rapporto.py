from pathlib import Path
import pandas as pd
import json
R=Path('eq13')
f=pd.read_csv(R/'sintesi.csv')
m=pd.read_csv(R/'mesi.csv')
d={}
for (c,b,s,v),t in m.groupby(['conto','modello','scenario','variante']):
 r=f.query("conto==@c and modello==@b and scenario==@s and variante==@v").iloc[0].to_dict()
 d[c+b+s+v]={**r,'nav':t.capitale.round(2).tolist()}
out="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · EQ13 | Selezione e calendario</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1060px;background:#f6f7f3;color:#132f38;padding:32px 4%;font:16px/1.48 system-ui}header{border-top:5px solid #163b46;padding:20px 0 0}small,footer{font-size:13px;color:#49636c}h1{font-size:clamp(28px,5vw,47px);letter-spacing:-.04em;line-height:1.04;margin:17px 0}h2{font-size:22px;letter-spacing:-.02em;margin:28px 0 7px}article{padding:10px 24px 20px;background:white;border:1px solid #d6dfdb;border-radius:12px}b{color:#006957}section{display:flex;flex-wrap:wrap;gap:14px;align-items:end}select{font:inherit;font-weight:600;background:white;color:inherit;padding:7px;border-radius:5px;border:1px solid #aebfba}label{font-size:14px;display:grid;gap:4px}svg{width:100%;display:block}table{border-collapse:collapse;font-size:14px;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px 7px;border-bottom:1px solid #e1e9e5;white-space:nowrap}th:first-child,td:first-child{text-align:left}th{font-size:12px;color:#43616b}.scroll{overflow:auto}#legend{font-size:13px;padding:12px 0;display:flex;flex-wrap:wrap;gap:13px}.dot{display:inline-block;width:11px;height:11px;border-radius:100%;margin-right:5px}.line{background:#e2eee8;padding:15px;margin-top:12px}p{margin:10px 0 18px}a{color:#06685a}footer{margin-top:24px} @media(max-width:600px){article{padding:8px}body{padding:16px 3%}select{font-size:13px}th,td{padding:7px 5px}}
</style>
<header><small>PERSEO &nbsp; / &nbsp; EQ13 &nbsp; · &nbsp; TRADE REPUBLIC &nbsp; · &nbsp; 23 DIC 2026</small>
<h1>Quanto conta la scelta degli ETF?</h1>
<p>Con le stesse date mensili e metà capitale per ETF, le coppie storiche rendono <b>12,87 punti annui in più</b> sul catalogo. Il contributo delle 23 revisioni a X dipende da pochi mesi.</p></header>
<article><h2>Capitale simulato sul catalogo</h2>
<section><label>Regola<select id="b"><option>X</option><option>UNICA</option><option>UO</option><option value="PARI_X">50/50 · coppie X</option><option value="PARI_D">50/50 · coppie UNICA</option></select></label>
<label>Limite di acquisto<select id="c"><option value="P">P · 1% dei volumi</option><option value="L">L · 5% dei volumi</option></select></label>
<label>Esecuzione<select id="s"><option value="base">Base</option><option value="ritardo">Una seduta dopo</option><option value="costo">Costo doppio in pb</option><option value="congiunto">Stress congiunto</option></select></label></section>
<div id="legend"></div><svg id="plot" viewBox="0 0 820 290" role="img" aria-label="Valore dei conti alle aperture mensili, in euro"></svg>
<div class="scroll"><table><thead><tr><th>Percorso</th><th>Finale €</th><th>CAGR</th><th>Calo max</th><th>Sharpe</th><th>Sortino</th><th>Ordini</th><th>Mediana 90</th></tr></thead><tbody id="rows"></tbody></table></div>
<div class="line" id="readout" aria-live="polite"></div>
<small>Dal 2 gennaio 2020 al 2 novembre 2026. La mediana dei 90 panieri è l’unica colonna esterna al catalogo. Il grafico usa aperture mensili, il calo massimo tutte le aperture. Nel controllo 50/50, CR ribilancia la stessa coppia nelle 23 date in più.</small></article>
<h2>Quanto regge il vantaggio?</h2>
<p>Analisi principale su P, scenario base. Gli scarti sono in punti di CAGR. Le bande al 95% coprono insieme i sei confronti. L’ultima colonna neutralizza i tre mesi più favorevoli per ogni singolo paniere.</p>
<div class="scroll"><table><thead><tr><th>Confronto</th><th>Catalogo</th><th>Banda</th><th>Mediana scarti</th><th>Banda</th><th>Vittorie</th><th>Senza 3 mesi</th></tr></thead><tbody>
<tr><td>Coppie · 50/50</td><td>+12,87</td><td>−4,84 / +30,58</td><td>+7,27</td><td>−7,95 / +22,49</td><td>81/90</td><td>47/90</td></tr>
<tr><td>Revisioni · X</td><td>+3,09</td><td>−3,55 / +9,74</td><td>+2,40</td><td>−1,83 / +6,63</td><td>83/90</td><td>25/90</td></tr>
<tr><td>Totale C − A · X</td><td>+17,88</td><td>+2,07 / +33,69</td><td>+10,65</td><td>−2,55 / +23,85</td><td>87/90</td><td>66/90</td></tr>
</tbody></table></div>
<h2>Prima la selezione mensile</h2><p>Le revisioni portano X dal 18,96% al 22,05%. Neutralizzando febbraio 2023, gennaio 2024 e giugno 2024, il contributo sul catalogo diventa −0,53 punti. Rimuovendo una revisione per volta, 14 aiutano e 9 penalizzano. La migliore è il 4 gennaio 2024 (+0,98 punti), la peggiore l’11 febbraio 2025 (−0,84). Gli effetti non si sommano.</p>
<p>Il vantaggio delle coppie precede il 2026. Fino al 2 gennaio 2026 a pari peso valeva +9,11 punti sul catalogo e +2,73 di mediana appaiata. La priorità è ricostruire la prima selezione U109 con dati disponibili all’epoca e valutarla su nuove date. UNICA resta il riferimento.</p>
<footer>Simulazione storica su panieri sovrapposti. Il confronto mensile conserva le stime dei due rami di EQ12. Un euro per ordine e 15 punti base per lato, 30 nello stress, stop con 10 o 20 punti aggiuntivi. P aggiunge 50 punti base sulle vendite oltre il 5% del volume mediano precedente. Dividendi lordi, niente imposte o liquidazione finale. Aperture Xetra indicative. Escludendo il 4–6 dicembre 2023, X C rende il 22,91% e rimangono due ordini maggiori del volume giornaliero riportato. Nessun ordine reale. <a href="https://github.com/AM1975MA/Test/blob/e9f785addaaef8fff03a9575d7140bd468c09b16/research/perseo_20261124/equity/eq13/PIANO.md">Piano registrato</a></footer>
<script>
const data=DATASET, el=id=>document.getElementById(id),fmt=(x,n=2)=>x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n}),pct=x=>fmt(100*x)+'%', pp=x=>(x>0?'+':'')+fmt(100*x);
const names={A:'A · autonoma',AM:'AM · autonoma allineata',CM:'CM · storica mensile',CR:'CR · stessi ETF',C:'C · storica completa'},col={A:'#b15b1d',AM:'#d5a570',CM:'#315bb0',CR:'#945799',C:'#007462'};
function draw(){const key=el('c').value+el('b').value+el('s').value, vs=Object.keys(names).filter(v=>data[key+v]),a=v=>data[key+v], max=Math.ceil(Math.max(...vs.flatMap(v=>a(v).nav))/5000)*5000;
el('legend').innerHTML=vs.map(v=>'<span><i class="dot" style="background:'+col[v]+'"></i>'+names[v]+'</span>').join('');
let svg='',x=i=>68+i*735/82,y=z=>255-237*z/max;
for(let i=0;i<=5;i++){let z=i*max/5;svg+='<path stroke="#dbe4e1" d="M68 '+y(z)+'h735"/><text x="60" y="'+(5+y(z))+'" text-anchor="end">'+fmt(z,0)+'</text>'}
for(let i=0;i<7;i++)svg+='<text x="'+x(12*i)+'" y="280">'+(2020+i)+'</text>';
for(const v of vs)svg+='<polyline fill="none" stroke="'+col[v]+'" stroke-width="2.6" '+(v=='AM'?'stroke-dasharray="4 5"':'')+' points="'+a(v).nav.map((z,i)=>x(i)+','+y(z)).join(' ')+'"/>';
el('plot').innerHTML=svg;
el('rows').innerHTML=vs.map(v=>{let r=a(v);return '<tr><td>'+names[v]+'</td>'+[fmt(r.finale,0),pct(r.cagr),pct(r.dd),fmt(r.sharpe),fmt(r.sortino),r.ordini,pct(r.mediana)].map(z=>'<td>'+z+'</td>').join('')+'</tr>'}).join('');
el('readout').innerHTML='Scarti di CAGR sul catalogo, in punti annui<br>'+vs.slice(1).map((v,i)=>vs[i]+' → '+v+' <b>'+pp(a(v).cagr-a(vs[i]).cagr)+'</b>').join(' &nbsp; · &nbsp; ');
} document.querySelectorAll('select').forEach(n=>n.onchange=draw);draw();
</script></html>"""
(R/'Perseo_EQ13.html').write_text(out.replace('DATASET',json.dumps(d,ensure_ascii=False,allow_nan=False)))
