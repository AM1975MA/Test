from indici import *
from stile import style
import json
a=pd.read_csv(O/'indici.csv')
t=pd.read_csv(O/'confronti.csv').query("rif=='UNICA'")
a=a.merge(t,on=['area','gruppo','mesi','freq','soglia','scenario','n','osservazioni','strategia'],how='left')
keys=['area','gruppo','mesi','scenario']
a['tipo']=a.freq+(100*a.soglia).round().astype(int).astype(str)
fields=['strategia','Sharpe','Sortino','CAGR','DD','vol','down','sotto','osservazioni','vinceSharpe','vinceSortino','entrambi','n']
data={'|'.join(map(str,k)):g[fields].round(7).fillna(-1).values.tolist() for k,g in a.groupby(keys+['tipo'])}
assert len(data)==480 and all(len(q)==8 for q in data.values())
def fmt(v,k=3):return f'{v:.{k}f}'.replace('.',',')
def options(label,p):
 return '<label>'+label+'<select>'+''.join(f'<option value="{i}">{s}</option>' for i,s in p)+'</select></label>'
sel=options('Mercato',[('TR','Trade Republic'),('EU','Europa'),('USA','USA')])+options('Universo',[('90','90 panieri'),('catalogo','Catalogo')]+[(s,s+' · 30 panieri') for s in ['40%','60%','80%']])+options('Periodo',[(34,'34 mesi'),(58,'58 mesi')])+options('Esecuzione',[('base','Base'),('cost','Costo doppio'),('lag','Ritardo'),('joint','Combinata')])+options('Frequenza e soglia',[('M0','Mensile · 0%'),('M2','Mensile · 2%'),('M4','Mensile · 4%'),('G0','Giorni · 0%')])
def table(head,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
base=a.query("area=='TR' and gruppo=='90' and tipo=='M0' and mesi==34 and scenario=='base'").sort_values('Sharpe',ascending=False)
cat=a.query("area=='TR' and gruppo=='catalogo' and tipo=='M0' and mesi==34 and scenario=='base'").set_index('strategia')
f=pd.read_csv(H/'filtri190.csv').query("area=='TR' and gruppo=='90' and mesi==34").set_index('strategia')
rows=[]
for r in base.itertuples():
 l=r.strategia
 rows.append([l,fmt(r.Sharpe),fmt(r.Sortino),fmt(cat.loc[l].Sharpe),fmt(cat.loc[l].Sortino),fmt(r.CAGR*100,2)+'%',fmt(100*r.DD,2)+'%','—' if l=='UNICA' else str(f.loc[l].passa)+'/90'])
short=table('Strategia|Sh 90|So 90|Sh catalogo|So catalogo|CAGR 90|Calo 90|Filtri 90',rows)
bands=pd.read_csv(O/'bande.csv').query("area=='TR' and gruppo=='90' and blocco==6")
rows=[]
for (s,b),g in bands.groupby(['strategia','rif'],sort=False):
 row=[s+' − '+b]
 for r in g.itertuples():row.extend([fmt(r.delta),f'[{fmt(r.inf95,2)}  …  {fmt(r.sup95,2)}]'])
 rows.append(row)
ci=table('Confronto|Δ Sharpe|Banda 95%|Δ Sortino|Banda 95%',rows)
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET191 | Sharpe e Sortino</title><style>"""+style+"""
.selector{grid-template-columns:repeat(auto-fit,minmax(145px,1fr))}td:first-child,th:first-child{position:sticky;left:0;background:#f3f7f8}tr.good td:first-child{background:#d6f2e7}td.top{color:#006955;background:#dcf4ea;font-weight:750}h2{max-width:900px}#descr{font-weight:620}select{max-width:100%}.scroll{max-width:100%} @media print{.scroll{overflow:visible}#esplora{display:none}} </style>
<header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET191 &nbsp; / &nbsp; 21 dicembre 2026</div>
<h1>DIN guida sui panieri TR. Sul catalogo cambia la classifica.</h1>
<p>Rischio e rendimento di otto strategie simulate dal 2 gennaio 2024 al 2 novembre 2026. UNICA resta il riferimento. La storia disponibile non dimostra un vantaggio stabile.</p>
<div class="cards"><div><b>1,350</b>Sharpe mediano di DIN<br>UNICA 1,215</div><div><b>3,261</b>Sortino mediano di DIN<br>UNICA 2,973</div><div><b>68 / 90</b>panieri TR in cui DIN supera UNICA su entrambi</div></div></div></header>
<nav><a href="#tr">Trade Republic</a><a href="#esplora">Simulazioni</a><a href="#decisione">Decisione</a><a href="#bande">Incertezza</a><a href="#metodo">Metodo</a></nav>
<main><section id="tr"><div class="tag">01 · Caso principale / TR</div><h2>Un rendimento maggiore può costare più rischio</h2>
<p>Sharpe (Sh) rapporta il rendimento in eccesso alla volatilità complessiva. Sortino (So) considera nella misura del rischio solo gli scarti sotto la soglia. A parità di metodo, valori più alti sono migliori. Caso base mensile con soglia zero.</p>"""+short+"""
<small>90 indica la mediana dei 90 panieri. Catalogo indica il singolo conto sull’intero universo disponibile. CAGR è la crescita annua composta. Calo indica il massimo arretramento alle aperture, espresso come perdita positiva. Filtri conta i panieri che soddisfano insieme i criteri di ET190 rispetto a UNICA.</small>
<div class="hint"><strong>Il caso S11.</strong> Prima per CAGR mediano TR (55,84%), scende a 1,226 di Sharpe e 2,694 di Sortino. DIN rende il 52,29% con volatilità del 34,48% contro il 43,66% di S11. Fra DIN e UNICA contano anche i mesi negativi, rispettivamente 10 e 13 su 34 in mediana. La deviazione sotto soglia di DIN è comunque più alta, 14,51% contro 13,90%.</div></section>
<section id="esplora"><div class="tag">02 · 480 confronti</div><h2>Varia un’ipotesi alla volta</h2><p>Sui 90 TR DIN resta prima per entrambi gli indici in tutte le 32 configurazioni. Sul catalogo, introducendo una seduta di ritardo nel caso principale, i primi posti passano a DIN e S11.</p>
<div class="selector">"""+sel+"""</div><div id="descr" aria-live="polite"></div><div id="target" class="scroll"></div>
<small>Ordinamento per Sharpe. Verde per il massimo di ciascun indice. Le ultime tre colonne contano le vittorie strette contro UNICA sullo stesso paniere. Sotto soglia è il numero mediano di periodi sotto l’obiettivo. Le 32 configurazioni riusano le stesse serie. Su schermi piccoli la tabella scorre in orizzontale.</small>
<noscript>Per variare la configurazione aprire il file nel browser con JavaScript attivo.</noscript></section>
<section id="decisione"><div class="tag">03 · Priorità TR</div><h2>Che cosa vale la pena verificare su nuovi mesi?</h2>
<h3>DIN per il rendimento corretto per il rischio</h3><p>Supera UNICA in 77 panieri per Sharpe e 69 per Sortino. Sul catalogo TR il calo base sale dal 26,31% al 28,26%. Lo scarto peggiore fra quattro scenari raggiunge 3,08 punti contro un limite di un punto. Solo 13 panieri passano tutti i filtri. Nei 90 europei DIN guida entrambi gli indici. Nei 90 USA prevalgono E14 per Sharpe ed E0414 per Sortino.</p>
<h3>UNICA con O_7 per l’osservazione settimanale</h3><p>Entrambi gli indici migliorano insieme in 70 panieri, con incrementi fra mediane contenuti (+0,012 e +0,032). Passa 32 volte i filtri. Solo tre interventi sul catalogo TR. Omettendo il 17 agosto 2026 la differenza di CAGR sui panieri scende da +0,83 a −0,63 punti. Osservare anche i mancati interventi. Nessun automatismo.</p>
<h3>E0013 per capire il costo della concentrazione</h3><p>Unica a passare i tre cataloghi in ET190. Sui 90 TR supera E14 per CAGR in 73 casi, per Sharpe in 16, per Sortino in 30 e per entrambi gli indici in 15. Il CAGR mediano sale di 1,68 punti e il calo di 3,46. Gli indici mediani peggiorano rispetto a E14 anche nei panieri USA ed EU. E0414 è una variante distinta di ET180.</p>
<details><summary>I cinque filtri di ET190</summary><p>CAGR base almeno un punto oltre UNICA e almeno pari a F7. Calo massimo entro un punto aggiuntivo nei quattro scenari. Nessuno svantaggio di CAGR nei tre stress. Vantaggio logaritmico positivo senza i tre migliori contributi mensili relativi. Gli indici di ET191 sono diagnostici e non modificano queste regole.</p></details></section>
<section id="bande"><div class="tag">04 · Quanto è precisa la stima?</div><h2>Tutte le bande simultanee comprendono lo zero</h2>
<p>Differenza fra mediane dei 90 TR. Il ricampionamento mantiene insieme i mercati e le strategie sulla stessa sequenza di mesi. I panieri condividono titoli e date. Il numero di vittorie descrive la sensibilità alla composizione.</p>"""+ci+"""
<small>Famiglia di 96 scarti, 4.000 calendari per lunghezza, blocchi circolari di 6 mesi. 3.991 validi, contro 3.989 a 3 mesi e 3.991 a 12. Esclusione dell’intero calendario se almeno un conto non ha perdite. Pochi ribassi possono gonfiare il Sortino. L’intervallo ampio lascia aperti sia un vantaggio sia una perdita. Nessuna correzione per la ricerca storica precedente.</small></section>
<section id="metodo"><div class="tag">05 · Metodo e limiti</div><h2>Prima il singolo conto, poi la mediana</h2><p>Valori simulati D2 fra prime aperture locali consecutive, netti di costi e prima delle imposte. USD per USA, EUR per EU e TR. Base di 15 punti base per lato più una unità per ordine. Stress di 30 punti base, ritardo di un’apertura, entrambi con 10 punti base aggiuntivi sugli stop. Posizioni ereditate. 58 mesi dal 3 gennaio 2022 come controllo sovrapposto, O_7 attivo solo dal 2024.</p>
<p>Per x pari al rendimento semplice meno la soglia del periodo, Sharpe = √k × media(x) / deviazione standard campionaria(x). Sortino = √k × media(x) / √media(min(x, 0)²), includendo gli zeri. k vale 12 o 252. Soglia e tasso privi di rischio fissati a zero per imitare la liquidità simulata. Al 2% e 4% annuo effettivo si usa la radice dodicesima del montante. Sono ipotesi, non tassi osservati. L’annualizzazione è convenzionale e risente dell’autocorrelazione.</p>
<p>Verifica retrospettiva. Restano da validare la disponibilità storica degli ETF, inclusi i cessati, rendimenti totali, spread, cambio e prezzi eseguibili. Nessuna previsione di rendimento o autorizzazione a operare.</p>
<p class="foot"><a href="https://web.stanford.edu/~wfsharpe/art/sr/sr.htm">Sharpe</a> · <a href="https://search.r-project.org/CRAN/refmans/PerformanceAnalytics/help/SemiDeviation.html">Deviazione sotto soglia</a> · <a href="https://github.com/AM1975MA/Test/blob/0e33811f5dcc0bddc0f53b56bf76769bbba09b54/research/perseo_20261124/et/et191/PIANO.md">Piano ET191</a> · <a href="https://github.com/AM1975MA/Test/blob/c4e9cba06521e8025c8e7dd6801989a4d557080a/research/perseo_20261124/et/et191/out/principale.csv">Dati aggregati</a></p></section></main>
<script>const data="""+json.dumps(data,separators=(',',':'),allow_nan=False)+""";
const inputs=Array.from(document.querySelectorAll('select')),fmt=(x,n=3)=>x.toFixed(n).replace('.',','),pc=x=>fmt(100*x,2)+'%';
function render(){
 const a=data[inputs.map(s=>s.value).join('|')].slice().sort((x,y)=>y[1]-x[1]),m=[1,2].map(j=>Math.max(...a.map(v=>v[j])));
 document.getElementById('descr').textContent=inputs.map(s=>s.selectedOptions[0].textContent).join(' · ');
 let html='<table><thead><tr>'+['Strategia','Sharpe','Sortino','CAGR','Calo','Volatilità','Dev. sotto soglia','Sotto soglia','Sh > UNICA','So > UNICA','Entrambi'].map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>';
 for(let v of a)html+='<tr><td>'+v[0]+'</td>'+[1,2].map(j=>'<td class="'+(v[j]===m[j-1]?'top':'')+'">'+fmt(v[j])+'</td>').join('')+v.slice(3,7).map(x=>'<td>'+pc(x)+'</td>').join('')+'<td>'+v[7]+'/'+v[8]+'</td>'+v.slice(9,12).map(x=>'<td>'+(x<0?'—':x+'/'+v[12])+'</td>').join('')+'</tr>';
 document.getElementById('target').innerHTML=html+'</tbody></table>'
}inputs.forEach(s=>s.onchange=render);render();</script></html>"""
(H.parent/'Perseo_ET191.html').write_text(html,encoding='utf-8')
