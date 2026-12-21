from stile import style
from pathlib import Path
import pandas as pd,json
H=Path(__file__).resolve().parent;O=H/'out'
a=pd.read_csv(O/'esiti.csv');t=pd.read_csv(O/'stress.csv');u=pd.read_csv(O/'differenze.csv')
L={'A':'A · DIN','B':'B · DIN + O_7','C':'C · DIN con difese','D':'D · E0013 modulata','E0013':'E0013','UNICA':'UNICA','F7':'F7','E14':'E14','UO':'UNICA + O_7'}
def fmt(x,n=3):return f'{x:.{n}f}'.replace('.',',')
def pc(x):return fmt(100*x,2)+'%'
def tbl(head,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def val(m,gr,label,h=34):
 return a[(a.area==m)&(a.gruppo==gr)&(a.nome==label)&(a.mesi==h)].iloc[0]
rows=[];cat=[];agg=[]
for k in L:
 r=val('TR','panieri',k)
 rows.append([L[k],pc(r.cagr),pc(r.DD),fmt(r.Sh),fmt(r.So),pc(r.joint),'—' if k=='UNICA' else f'{r.passa}/90'])
 if k not in ['F7','E14','UO']:
  for gr,tab in [('catalogo',cat),('panieri',agg)]:
   market=[val(m,gr,k) for m in ['USA','EU','TR']]
   tab.append([L[k],*[pc(q.cagr) for q in market],*['—' if k=='UNICA' else (('Sì' if q.passa else 'No') if gr=='catalogo' else str(q.passa)+'/90') for q in market]])
base=tbl('90 panieri TR|CAGR|Calo|Sharpe|Sortino|CAGR con stress|Superano',rows)
catalog=tbl('Cataloghi|CAGR USA|CAGR EU|CAGR TR|Passa USA|Passa EU|Passa TR',cat)
panels=tbl('Panieri|CAGR USA|CAGR EU|CAGR TR|Passano USA|Passano EU|Passano TR',agg)
def opts(label,obj):
 return '<label>'+label+'<select>'+''.join(f'<option value="{k}">{v}</option>' for k,v in obj)+'</select></label>'
sel=opts('Area',[('TR','Trade Republic'),('USA','USA'),('EU','Europa')])+opts('Universo',[('panieri','90 panieri'),('catalogo','Catalogo')]+[(s,s+'% · 30 panieri') for s in ['40','60','80']])+opts('Periodo',[(34,'34 mesi'),(58,'58 mesi')])+opts('Esecuzione',[('base','Base'),('cost','Costo doppio'),('lag','Ritardo'),('joint','Combinata')])
data={}
for key,f in t.groupby(['area','gruppo','mesi','scenario']):
 keystr='|'.join(map(str,key));g=f.set_index('nome')
 data[keystr]=[[name,*map(float,g.loc[k,['cagr','DD','Sh','So','deltaG','deltaDD']])] for k,name in L.items()]
assert len(data)==120
h="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET192 | Quattro strategie sui tre mercati</title><style>"""+style+"""
.selector{grid-template-columns:repeat(auto-fit,minmax(153px,1fr))}td:first-child,th:first-child{position:sticky;left:0;background:#f1f5f6}td.best{color:#056052;background:#e2f5ef;font-weight:bold}.scroll{max-width:100%}select{max-width:100%}#caption{font-weight:620}.intro{font-size:18px}.row{display:grid;grid-template-columns:155px 1fr 50px;gap:12px;align-items:center;font-size:14px;padding:5px 0}.row b{text-align:right}.bar{height:13px;background:#edf2f2;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%;background:#167665}.bar i.alt{background:#58768a}@media(max-width:580px){.row{grid-template-columns:110px 1fr 40px;gap:5px;font-size:13px}td,th{padding:9px 7px}}@media print{#inter{display:none}.scroll{overflow:visible}}</style>
<header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET192 &nbsp; / &nbsp; 21 dicembre 2026</div><h1>DIN con difese limita le perdite su TR. E0013 modulata supera i tre cataloghi.</h1><p>Quattro varianti a confronto su USA, Europa e Trade Republic. Risultati storici dal 2 gennaio 2024 al 2 novembre 2026. UNICA resta il riferimento.</p>
<div class="cards"><div><b>54,16%</b>CAGR mediano più alto sui 90 TR<br>C · DIN con difese</div><div><b>1,378 / 3,380</b>Sharpe e Sortino mediani più alti sui 90 TR<br>B · DIN + O_7</div><div><b>3 su 3</b>cataloghi che superano i filtri<br>D · E0013 modulata</div></div></div></header>
<nav><a href="#tr">TR</a><a href="#mercati">Tre mercati</a><a href="#inter">Esplora</a><a href="#prove">Contributi</a><a href="#metodo">Metodo</a></nav>
<main><section id="tr"><div class="tag">01 · Trade Republic</div><h2>Due miglioramenti diversi per DIN</h2><p class="intro">C prende il primo posto per rendimento e calo massimo mediano fra le quattro varianti. B guida sui due indici di rischio. La distanza di CAGR fra B e C è di appena 0,09 punti.</p>"""+base+"""
<small>Mediane calcolate separatamente per misura. Calo massimo alle aperture, espresso come perdita positiva. Stress combinato con costi doppi, una seduta di ritardo e maggior costo sugli stop. L’ultima colonna conta quanti conti rispettano tutte le condizioni, compreso il controllo aggiuntivo per O_7.</small>
<h3>Dove si fermano i quattro modelli?</h3><p>Nei 90 TR il filtro più selettivo richiede di conservare un vantaggio rispetto a UNICA anche senza i tre migliori mesi relativi. Il grafico mostra il numero di conti che supera questo singolo filtro.</p>"""
for k in ['A','B','C','D','UO']:
 q=val('TR','panieri',k)
 h+=f'<div class="row"><span>{L[k]}</span><div class="bar"><i class="{"" if k!="UO" else "alt"}" style="width:{q.treMesi/90*100:.3f}%"></i></div><b>{q.treMesi}/90</b></div>'
h+="""<div class="hint"><strong>Il controllo da mantenere.</strong> UNICA + O_7 supera l’insieme dei filtri in 32 panieri TR, più di ciascuna variante. Il suo CAGR mediano è però inferiore a quello di tutte e quattro. Le soglie premiano anche la tenuta del vantaggio e il controllo del calo massimo.</div></section>
<section id="mercati"><div class="tag">02 · Trasferibilità</div><h2>Catalogo intero e panieri rispondono a domande diverse</h2><p>Il catalogo usa tutto l’universo ammesso dal simulatore. I panieri misurano la sensibilità a un insieme di ETF diverso. I tre conti restano separati.</p>"""+catalog+panels+"""
<p>Sui 90 abbinamenti internazionali per taglia e indice, D supera UNICA per CAGR in tutte e tre le aree in 62 casi. Solo due terne superano anche tutti i filtri. E0013 originale ottiene rispettivamente 55 e due. A, B e C non superano tutti i filtri in nessuna terna. L’Europa penalizza l’aggiunta settimanale a DIN.</p>
<p>Sul catalogo TR E0013 originale ottiene 89,81% di CAGR e un calo massimo del 27,15%. Con D il calo scende al 26,85% a fronte di un CAGR dell’86,77%. Anche Sharpe e Sortino calano leggermente. La modulazione è quindi una scelta di contenimento del rischio che ha un costo sul catalogo.</p></section>
<section id="inter"><div class="tag">03 · Verifica interattiva</div><h2>Confronta le 120 configurazioni</h2><div class="selector">"""+sel+"""</div><p id="caption" aria-live="polite"></p><div id="target" class="scroll"></div>
<small>In verde il risultato migliore tra le quattro varianti. Gli scarti sono differenze rispetto a UNICA nello stesso scenario, in punti percentuali. Un valore negativo nella colonna Δ calo indica perdite massime inferiori. Su smartphone la tabella scorre in orizzontale.</small><noscript>Aprire il file nel browser con JavaScript per i filtri.</noscript></section>
<section id="prove"><div class="tag">04 · Effetti delle singole modifiche</div><h2>Quanto resta quando si tolgono i mesi migliori?</h2>
<h3>B · Una lettura settimanale può bastare</h3><p>Sul catalogo TR, 143 letture aggiuntive e cinque cambi temporanei di peso fra i due ETF di DIN. Il numero di ordini simulati sale da 192 a 210. Nei panieri TR B migliora insieme CAGR, Sharpe e Sortino rispetto a DIN in 80 casi su 90. Togliendo a turno un solo mese, il vantaggio di rendimento su DIN resta positivo in ogni omissione per 71 conti. Senza i tre mesi più favorevoli ne restano 39.</p>
<h3>C · La difesa ha funzionato soprattutto nell’aprile 2025</h3><p>La modifica aggiunge il tetto di crisi e la protezione dagli shock di UNICA, mantenendo lo stop adattivo di DIN. Sul catalogo TR il calo passa dal 28,26% al 25,22%. Nei 90 TR il vantaggio cumulato mediano su DIN è dell’1,112%. Omettendo il contributo di aprile 2025 resta lo 0,007%. La diagnosi rimuove un contributo contabile dal percorso già simulato e non ricostruisce le decisioni successive.</p>
<h3>D · Ridurre il sovrappeso se il favorito è più volatile</h3><p>Il coefficiente applicato al solo incremento di E0013 rispetto a E14 è il rapporto tra volatilità del secondo e del favorito, con massimo uno. Si usano 64 chiusure anteriori al piano e almeno 42 rendimenti appaiati. Se mancano dati si torna ai pesi E14. Su TR 1.146 incrementi attenuati su 2.123 possibili nei 90 panieri. D riduce il calo in 87 casi e migliora entrambi gli indici in 67. Migliora anche il CAGR in 35 dei 67.</p>
<h3>Verifica a 58 mesi</h3><p>Dal 3 gennaio 2022 D resta l’unica delle quattro a passare i tre cataloghi. Nei 90 TR B guida per CAGR mediano (33,36%) e C per superamenti (31 su 90). Gli interventi delle varianti partono dal 2024. Le finestre si sovrappongono.</p></section>
<section id="metodo"><div class="tag">05 · Metodo e decisione</div><h2>Esito statistico inconclusivo</h2><p>Tutte le 126 bande simultanee al 95% comprendono zero a 6 mesi, anche ripetendo a 3 e 12. Sui 90 TR il vantaggio di CAGR di B su A è +1,78 punti, con banda da −4,51 a +8,07. Per C su A è +1,87 punti, da −4,15 a +7,88. I panieri condividono titoli e date. La verifica indipendente conferma i calcoli sui dati storici.</p>
<details open><summary>Criteri di ET190 e confronto settimanale</summary><p>Almeno un punto di CAGR oltre UNICA e almeno quanto F7. Calo massimo entro un punto aggiuntivo in tutti e quattro gli scenari. Vantaggio non negativo nei tre stress e positivo dopo aver eliminato i tre migliori contributi mensili relativi. O_7 deve inoltre migliorare la base a cui viene applicata. B passa i cinque filtri comuni in 20 panieri TR e il requisito aggiuntivo ne lascia 17.</p></details>
<details open><summary>Dati, costi e rischio</summary><p>Valori simulati prima delle imposte, EUR per TR ed EU e USD per USA. Base 15 punti base per lato più una unità per ordine. Stress a 30 punti base, ritardo di un’apertura, entrambi con ulteriori 10 punti base sugli stop. Sharpe e Sortino annualizzati con √12 sui rendimenti mensili semplici, tasso e soglia zero. Il primo usa la deviazione standard campionaria, il secondo la radice della media dei quadrati delle sole parti negative, includendo gli zeri.</p></details>
<p>Rimangono da verificare su dati nuovi l’idoneità storica degli ETF, i cessati, i rendimenti totali, gli spread, il cambio e i prezzi eseguibili. Nessuna promozione operativa. Per la prossima ricerca su TR propongo di misurare il valore aggiunto degli avvisi sulla base protetta.</p>
<p class="foot"><a href="https://github.com/AM1975MA/Test/blob/94cf78df1480e26998ab78f61cfc2ccee0326ddc/research/perseo_20261124/et/et192/PIANO.md">Piano iniziale</a> · <a href="https://github.com/AM1975MA/Test/commit/32a89f26623cfa195ea0d202f55e39a5ec681af9">Controlli e risultati aggregati</a></p></section></main>
<script>const data="""+json.dumps(data,allow_nan=False,separators=(',',':'))+""";
const inputs=Array.from(document.querySelectorAll('select')),fmt=(x,n=3)=>x.toFixed(n).replace('.',','),pc=x=>fmt(100*x,2)+'%';
function render(){
 const a=data[inputs.map(s=>s.value).join('|')],m=[1,2,3,4].map(j=>(j===2?Math.min:Math.max)(...a.slice(0,4).map(v=>v[j])));
 document.getElementById('caption').textContent=inputs.map(s=>s.selectedOptions[0].textContent).join(' · ');
 let h='<table><thead><tr>'+['Strategia','CAGR','Calo','Sharpe','Sortino','Δ CAGR','Δ calo'].map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>';
 a.forEach((v,i)=>{h+='<tr><td>'+v[0]+'</td>'+[1,2,3,4].map(j=>'<td class="'+(i<4&&v[j]===m[j-1]?'best':'')+'">'+(j<=2?pc(v[j]):fmt(v[j]))+'</td>').join('')+v.slice(5,7).map(x=>'<td>'+fmt(100*x,2)+'</td>').join('')+'</tr>'});
 document.getElementById('target').innerHTML=h+'</tbody></table>'
}inputs.forEach(s=>s.onchange=render);render();</script></html>"""
(H.parent/'Perseo_ET192.html').write_text(h)
