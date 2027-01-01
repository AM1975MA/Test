"""Rapporto HTML offline. Usa unicamente tabelle aggregate."""
from pathlib import Path
import pandas as pd,json,sys
src=Path(__file__).parent/'out'
def records(f):
    a=pd.read_csv(src/(f+'.csv'))
    if f=='periodi':a=a[~a.periodo.str.startswith('a')]
    if f=='bande':a=a[a.misura.isin(['BA','CB','CA','BD'])]
    return json.loads(a.to_json(orient='records',double_precision=12))
d={f:records(f) for f in ['scelta','attribuzione','bande_E','bande','periodi','fasi_E','modelli']}
s="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo X7 · Continuità e momentum</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142e40;background:#f4f6f5;font:16px/1.53 system-ui,-apple-system,sans-serif;font-variant-numeric:tabular-nums}main{max-width:970px;margin:auto;padding:28px 22px 60px}header{background:#102e42;color:white;padding:28px 32px;border-radius:20px}h1{font-size:clamp(28px,5vw,43px);line-height:1.13;max-width:770px;margin:12px 0;letter-spacing:-.03em}header p{max-width:750px;color:#d4e4e6;margin:0}small,.k{font-size:12px;letter-spacing:.1em;font-weight:720;text-transform:uppercase;color:#09685e}header small{color:#8fddc8}h2{font-size:23px;line-height:1.22;letter-spacing:-.02em;margin:8px 0 12px}section{padding:24px 26px;background:white;border-radius:15px;margin-top:16px;border:1px solid #dfe6e5}p{margin:10px 0}article{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}article div+div{border-left:1px solid #d9e3e3;padding-left:22px}strong{font-weight:710}article b{display:block;color:#07695e;font-size:26px;letter-spacing:-.02em}nav{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;padding:18px 0 0}button{color:#20394b;border:1px solid #b5c7c7;border-radius:9px;padding:9px 16px;font:bold 15px system-ui;cursor:pointer;background:white}button[aria-pressed=true]{color:white;background:#09695e;border-color:#09695e}select{font:inherit;background:white;color:inherit;padding:5px;border:1px solid #bfd2d0;border-radius:7px}.muted,footer{font-size:14px;color:#4e6570}.sep{border-top:1px solid #dde6e7;margin-top:18px;padding-top:16px}.pull{background:#e8f5ef;border-left:4px solid #097362;padding:12px;font-weight:600}.track{position:relative;height:22px;border-radius:3px;background:#eff3f5;background-image:linear-gradient(to right,transparent 49.8%,#7f909c 49.8%,#7f909c 50.2%,transparent 50.2%)}.line{display:grid;grid-template-columns:130px 1fr 85px;gap:10px;align-items:center;margin:10px 0;font-size:15px}.line b{text-align:right}.bar{position:absolute;background:#507692;height:12px;top:5px;border-radius:2px}.tbl{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;margin:5px 0 12px}th,td{font-size:14px;padding:9px 7px;border-bottom:1px solid #e1e9e9;text-align:right}th{color:#48616b;font-weight:620}th:first-child,td:first-child{text-align:left;padding-left:0}footer{padding:21px 0}a{color:#08665c}summary{cursor:pointer;font-weight:650}details{margin-top:12px}#key{font-size:14px} @media(max-width:620px){main{padding:12px}header,section{padding:18px 15px}article{display:block}article div+div{border:0;border-top:1px solid #dce5e4;margin-top:15px;padding:14px 0 0}.line{grid-template-columns:95px 1fr 66px;font-size:13px;gap:5px}button{font-size:14px;padding:8px 10px}h2{font-size:21px}th,td{font-size:13px;padding:8px 5px}body{font-size:15px}}@media print{body{background:white}section,header{break-inside:avoid}nav{display:none}header{color:#132f43;background:white;padding:0}header p,header small{color:inherit}}
</style>
<main><header><small>Perseo ETF &nbsp; / &nbsp; X7 &nbsp; / &nbsp; 1 gennaio 2027</small>
<h1>Quando conviene dare più peso alla continuità dei rialzi?</h1>
<p>Negli USA a 21 sedute la partecipazione ai rialzi è un indizio utile. A cinque sedute le condizioni studiate non bastano a riconoscere in anticipo il calo del 2026.</p></header>
<section><small>Conclusione · USA</small><article>
<div><b>+0,093 → −0,073</b><strong>Il segnale settimanale si inverte</strong><p>Il confronto fra 2025 e 2026 tiene conto di momentum, volatilità e beta. A parità delle sette condizioni comuni resta il 94,6% del calo osservato su quelle date. Il segno resta negativo in tutte le 24 esclusioni di un singolo ETF.</p></div>
<div><b>0,1010 di IC</b><strong>La regola a 21 sedute merita verifica</strong><p>Alternare i due criteri supera il momentum e la loro media. Il vantaggio sulla sola continuità è incerto. Nel 2025–26 la regola ottiene 0,0539 contro 0,0564 per la continuità.</p></div></article>
<div class="muted">L’IC è la correlazione di rango media fra la previsione e il rendimento futuro. Un valore positivo indica che gli ETF meglio classificati tendono a fare meglio degli altri. Non misura il rendimento del conto.</div></section>
<nav><div id="markets" aria-label="Mercato"></div><div id="horizons" aria-label="Orizzonte"></div></nav>
<section id="compare"><small id="sample"></small><h2>Quale segnale ordina meglio gli ETF?</h2>
<p>La regola usa la continuità se più della metà degli ETF idonei è salita nelle ultime 21 sedute. Altrimenti usa il momentum. La graduatoria riguarda il quinto con maggiore probabilità di movimenti estremi.</p>
<div id="bars"></div><div id="key" class="muted"></div><div id="concl" class="pull"></div>
<div class="sep"><strong>Confronto fra le due condizioni</strong><div id="states" class="tbl"></div></div>
<label class="muted">Intervalli simultanei al 95% con blocchi di <select id="block"><option>126</option><option>42</option></select> sedute</label>
<div id="limits" class="tbl"></div><p class="muted">Un intervallo che include lo zero lascia incerto il vantaggio. Le fasi corrispondono alle diverse partenze del calendario e condividono la stessa storia.</p>
<details open><summary>Confronto nei diversi periodi</summary><div id="periods" class="tbl"></div></details></section>
<section><small id="fit"></small><h2>Cosa aggiunge la continuità al modello?</h2>
<p>Il modello A usa momentum, volatilità e beta. B aggiunge la continuità. C consente al suo peso di variare con partecipazione, volatilità e persistenza delle graduatorie. Le stime si aggiornano ogni 21 sedute con soli risultati già maturati.</p>
<div class="tbl" id="learn"></div><p id="stat" class="muted"></p><p class="muted">I due confronti usano campioni diversi. Per stimare i modelli servono tutte e tre le condizioni e almeno 126 date di addestramento. L’IC parziale richiede otto ETF, soglia mai raggiunta in EU sul campione idoneo.</p></section>
<section><small>Rischio di concentrazione · USA a 5 sedute</small><h2>Quanto conta il primo ETF?</h2>
<p>Nel 2026 disponibile, B e A indicano un primo ETF diverso in 129 date su 190. Il primo di B perde in media 107,0 punti base rispetto a quello di A su tutte le 190 date. Escludendo aprile, il mese con l’impatto maggiore, perde ancora 28,3 punti base.</p>
<p>Nel 2022–24 la differenza era +8,3 punti base. Togliendo giugno 2022 diventa −12,1. Le medie riguardano intervalli lordi sovrapposti, prima di ogni costo. Non vanno sommate.</p></section>
<section><small>Decisione</small><h2>Conservare F13 Z e I150</h2><p>Il prossimo controllo riguarda la scelta fra segnali negli USA a 21 sedute. Registrare la graduatoria alla chiusura prima di conoscerne l’esito e confrontarla con la continuità sempre attiva. Le sei simulazioni di registrazione hanno riprodotto i punteggi storici. Nessuna osservazione prospettica disponibile in questa prova.</p>
<details><summary>Metodo e limiti</summary><p>Continuità e momentum usano la stessa finestra di 231 rendimenti, con termine 21 sedute prima del segnale. La prima misura il saldo delle giornate positive e negative. Il secondo misura il rendimento sull’intera finestra. La combinazione fissa dà pari peso ai ranghi standardizzati.</p><p>Importo medio scambiato in 21 sedute di almeno un milione di unità della valuta locale, rimozione dei cloni secondo X6B. Rendimenti fra l’apertura successiva al segnale e quella dopo 5 o 21 sedute. Il campione dipende dalla disponibilità degli strumenti. TR ed EU condividono esposizioni.</p><p>Le bande usano 4.999 ricampionamenti a blocchi per mercato e famiglia. X7E è un’analisi esplorativa svolta dopo aver osservato X7D. I dati fino al 2 novembre 2026 sono già stati usati. L’ultima data utile varia per mercato. Nessuna simulazione di portafoglio o ordine effettivo.</p></details></section>
<footer>Perseo · Ricerca storica X7 &nbsp;·&nbsp; <a href="https://github.com/AM1975MA/Test/blob/724326e53a9d0b30256953bc9fe9f409fa9d4f1c/research/perseo_20261124/et/rd_x7/PIANO.md">Protocollo iniziale</a> &nbsp;·&nbsp; <a href="https://github.com/AM1975MA/Test/blob/a2d8050cff2cd8969c49d8d249301e822584fd13/research/perseo_20261124/et/rd_x7/ESTENSIONE.md">Estensione</a></footer>
</main><script>
const data=DATA_HERE, el=id=>document.getElementById(id);
let area='USA',H=21;
const n=x=>x.toLocaleString('it-IT'),f=(x,s=false)=>x==null?'—':(s&&x>0?'+':'')+x.toFixed(4).replace('.',',').replace('-','−');
const tab=(id,head,rows)=>el(id).innerHTML='<table><thead><tr>'+head.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+t+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
function render(){
 for(let [k,opts] of [['markets',['USA','TR','EU']],['horizons',[5,21]]]){
 let a=el(k);a.replaceChildren();for(let x of opts){let b=document.createElement('button');b.textContent=x+(k==='markets'?'':' sedute');b.setAttribute('aria-pressed',String(x===area||x===H));b.onclick=()=>{if(k==='markets')area=x;else H=x;render()};a.append(b,document.createTextNode(' '))}}
 const get=k=>data[k].filter(r=>r.area===area&&r.H===H),s=get('scelta'),t=s[0],lev=Number(el('block').value);
 const band=(k,m)=>get(k).find(r=>r.misura===m&&r.blocco===lev);
 el('sample').textContent=area+' · '+H+' sedute · '+n(t.n)+' date · X7E';
 let bars=[['Regola',t.scelta],['Continuità',t.freq],['Momentum',t.mom],['Media fissa',t.media]];
 el('bars').innerHTML=bars.map(([label,x],i)=>'<div class="line"><span>'+label+'</span><div class="track"><div class="bar" style="left:'+(50+Math.min(x,0)*400)+'%;width:'+Math.abs(x)*400+'%;background:'+(i===0?'#087467':x<0?'#b24b36':'#6286a2')+'"></div></div><b>'+f(x)+'</b></div>').join('');
 el('key').textContent='IC medio da −0,125 a +0,125. La linea centrale indica zero.';
 const ph=get('fasi_E'),win=ph.filter(r=>r.su_freq>0).length;
 el('concl').textContent='Scarto della regola sulla continuità di '+f(t.su_freq,true)+' in media. Vantaggio in '+win+' fasi su '+ph.length+'.';
 tab('states',['ETF in rialzo','Date','Continuità','Momentum'],get('attribuzione').filter(r=>r.periodo==='totale').map(r=>[r.partecipazione?'Oltre il 50%':'Fino al 50%',n(r.n),f(r.freq),f(r.mom)]));
 tab('limits',['Regola contro','Scarto IC','Limite inf.','Limite sup.'],[['Continuità','su_freq'],['Momentum','su_mom'],['Media fissa','su_media']].map(([l,m])=>{let b=band('bande_E',m);return [l,f(b.media,true),f(b.inf,true),f(b.sup,true)]}));
 tab('periods',['Periodo','Date','Regola','Continuità','Momentum'],s.slice(1).map(r=>[r.periodo.replace('fino2019','Fino al 2019'),n(r.n),f(r.scelta),f(r.freq),f(r.mom)]));
 let p=get('periodi').filter(r=>r.n_previsioni),b=band('bande','BA');
 el('fit').textContent=area+' · '+H+' sedute · X7P';
 tab('learn',['Periodo','Date','IC di A','IC di B','IC di C','B meno A'],p.map(r=>[r.periodo,n(r.n_previsioni),f(r.A),f(r.B),f(r.C),f(r.BA,true)]));
 el('stat').textContent='Scarto medio di B su A con intervallo al 95% da '+f(b.inf,true)+' a '+f(b.sup,true)+' su blocchi di '+lev+' sedute.';
}
el('block').onchange=render;render()
</script></html>"""
Path(sys.argv[1]).write_text(s.replace('DATA_HERE',json.dumps(d,ensure_ascii=False,separators=(',',':'))))
