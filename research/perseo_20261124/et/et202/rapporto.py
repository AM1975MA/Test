from analisi import *
from html import escape
import sys,re
sys.path.insert(0,'et196')
from stile import style
def num(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(x*100)+'%'
def tab(c,r):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in c)+'</tr></thead><tbody>'+''.join('<tr class="'+{'A':'good'}.get(str(x[0]),'')+'">'+''.join('<td>'+str(j)+'</td>' for j in x)+'</tr>' for x in r)+'</tbody></table></div>'
import json

def table(n):
 a=pd.read_csv(O/'metriche.csv').query("gruppo=='catalogo' and scenario=='base' and conto==@n")
 b=pd.read_csv(O/'attivita.csv').query("scenario=='base' and conto==@n")
 u=pd.read_csv(O/'confronti.csv').query("gruppo=='panieri' and conto==@n")
 a=a.merge(b,on=['variante','modello']).merge(u[['modello','variante','superiori','delta']],how='left')
 rows=[]
 for m in mod:
  for x in a[a.modello==m].itertuples():
   rows.append([x.variante,m,pct(x.cagr),pct(x.calo),num(x.sharpe),num(x.sortino),pct(x.cassaMedia),int(x.ordini),num(x.costi,0)+' €',str(int(x.superiori))+'/90' if x.variante!='A' else '—',num(100*x.delta) if x.variante!='A' else '—'])
 return tab(['Lista','Modello','CAGR','Calo max','Sharpe','Sortino','Cassa','Ordini','Costi','Vittorie','Δ med. pp'],rows)
def run():
 a=np.load(T/'lista_TR.npz');d=pd.DatetimeIndex(a['dates']);ks=a['ks']
 tick=a['tickers'];f=pd.read_csv(T/'universo_TR.csv').fillna('');assert (f.ticker==tick).all()
 codes=f[['simbolo','ticker','nome']].values.tolist()
 series=pd.read_csv(O/'lista_settimane.csv').query("area=='TR'")
 days=[]
 for w,v in enumerate(series.itertuples()):
  assert str(d[ks[w]].date())==v.data
  days.append([v.data,v.vigilia,v.Q_acquistabili,v.D_acquistabili,v.D_entra,v.D_rientra,v.D_esce,v.sospesa,any(getattr(v,'cop_'+h)<.5*getattr(v,'mediana20_'+h) for h in ('5','21','63'))])
 active=a['mask'][2,ks];q=a['mask'][1,ks]
 state=np.select([a['sospesa'][:,None],a['esce'][:,1]&~q,a['esce'][:,1],~q,a['rientra'][:,1],a['entra'][:,1],a['debole'],active],[8,6,5,7,3,2,4,1],default=0)
 assert np.array_equal(active,(state>=1)&(state<=4))
 assert np.array_equal((state==5)|(state==6),a['esce'][:,1])
 ww=[''.join(map(str,row.tolist())) for row in state]
 payload=json.dumps([codes,days,ww],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 svg='<svg viewBox="0 0 920 210" role="img" aria-label="Numero di ETF acquistabili per settimana">'
 for y in [0,500,1000,1500]:
  yy=180-y*.105
  svg+=f'<path d="M50 {yy}H905" stroke="#dee6e6"/><text x="1" y="{yy+4}" font-size="12">{y}</text>'
 for i in [0,52,104,138]:
  svg+=f'<text x="{50+i*5.8}" y="202" font-size="12">{d[ks[i]]:%m/%y}</text>'
 for m,color in [(q,'#8094aa'),(active,'#08775d')]:
  pts=' '.join(f'{50+i*5.8:.1f},{180-y*.105:.2f}' for i,y in enumerate(m.sum(axis=1)))
  svg+=f'<polyline points="{pts}" stroke="{color}" stroke-width="2.1" fill="none"/>'
 svg+='</svg>'
 h="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET202A · Lista storica TR</title><style>"""+style+"""
 input,button{padding:10px;font:inherit;border:1px solid #96b0ba;border-radius:6px;max-width:100%}button{background:#08665d;color:white;cursor:pointer}#tbl{max-height:430px}#tbl th{position:sticky;top:0}#tbl td{text-align:left}#tbl td:last-child{white-space:normal;min-width:260px}#match{display:inline-block;margin:8px}#find{width:360px}.warntext{color:#963d01;font-weight:650}</style>
 <header><div><p>PERSEO　/　ET202A　·　22 DIC 2026</p><h1>Tutti gli ETF restano osservati. Quali ammettere agli acquisti?</h1><p>Simulazione storica TR dal 2 gennaio 2024 al 2 novembre 2026. La lista serve a verificare una regola di ricerca. Non indica cosa acquistare oggi.</p>
 <div class="cards"><div><b>1.848</b>ETF del catalogo</div><div><b>745</b>ammessi in media con D</div><div><b>0 su 90</b>panieri migliorati con D su X, sia L sia P</div></div></div></header>
 <nav><a href="#lista">Esplora la lista</a><a href="#conti">Risultati</a><a href="#verifica">Qualità dei segnali</a><a href="#regole">Metodo</a></nav>
 <main><section id="lista"><h2>Lista TR settimana per settimana</h2><p><strong>A</strong> mantiene l’universo iniziale. <strong>Q</strong> richiede serie di prezzi sufficientemente complete. <strong>D</strong> richiede anche un movimento positivo rispetto alla volatilità. I colori mostrano <b style="color:#627c94">Q</b> e <b style="color:#08775d">D</b>. Le due sospensioni azzerano i permessi di acquisto per una settimana.</p><div class="chart">"""+svg+"""</div>
 <div class="selector"><label>Prima seduta della settimana<select id="date"></select></label><label>Filtro della tabella<select id="mode"><option value="D">D · Ammessi</option><option value="in">D · Ingressi, inclusi i rientri</option><option value="re">D · Solo rientri</option><option value="out">D · Uscite</option><option value="Q">Q · Dati sufficienti</option><option value="all">Tutto il catalogo</option></select></label></div>
 <p id="stat" aria-live="polite"></p><p id="alert" class="warntext"></p>
 <label><input id="find" type="search" placeholder="Cerca per simbolo, ISIN o nome" aria-label="Cerca ETF"></label> <button id="dl">Esporta CSV</button><span id="match"></span>
 <div id="tbl" class="scroll"><table><thead><tr><th>Simbolo</th><th>ISIN</th><th>Stato D</th><th>ETF</th></tr></thead><tbody id="result"></tbody></table></div><noscript>Per cercare i ticker apri il file in un browser con JavaScript. L'ultima lista è anche nel file ZIP.</noscript>
 <p class="foot">Ultima lettura del test il 26/10/2026, chiusure fino al 23/10. 737 ammessi, 54 ingressi di cui 52 rientri e 72 uscite. L’ultima apertura del 2 novembre serve per la valorizzazione. I simboli identificano le serie di prezzo del progetto.</p></section>
 <section id="conti"><h2>La lista D riduce l’esposizione</h2><p>Su X nel conto L, 56 dei 111 acquisti originari cadrebbero fuori lista. Di questi, 53 superano Q. La cassa media passa dal 16,5% al 48,8%. Nel nuovo percorso risultano 59 acquisti e 61 vendite, di cui 10 su ETF fuori lista. La minore perdita massima si accompagna a un rendimento inferiore e a un peggioramento di Sharpe e Sortino.</p>
 <h3>L · Acquisti entro il 5% del volume mediano precedente</h3>"""+table('L')+"""<h3>P · Limite all’1% e maggiorazione sulle vendite grandi</h3>"""+table('P')+"""
 <p class="foot">Catalogo TR, scenario base. Cassa media senza crediti per dividendi. Le ultime due colonne riportano quanti dei 90 panieri battono A e la mediana delle differenze di CAGR in punti percentuali, a parità di modello. I panieri condividono periodi e strumenti.</p>
 <p class="hint"><strong>Nessuna promozione.</strong> Con Q, UO migliora in 62 e 67 panieri. Escludendo dal confronto i tre mesi più favorevoli, il saldo relativo sul catalogo scende a −1,21% e −0,06%. Le bande simultanee al 95% per Q comprendono lo zero. X rimane candidata di ricerca, UNICA il riferimento.</p></section>
 <section id="verifica"><h2>La riduzione del rumore è misurabile?</h2>
 <p>Fra gli ETF TR con dati sufficienti, gli ammessi da D guadagnano in media 0,27 punti in più degli esclusi a 20 sedute, ma prevalgono in appena 17 mesi su 34. La correlazione media di rango passa da 0,121 con A a 0,122 con D. D conserva il 61,5% dei primi dieci originali.</p>
 <h3>Se si scorre la classifica fino a dieci ammessi</h3><p>Verifica esplorativa a pesi uguali sui primi dieci di ORIG. Il confronto usa solo i mesi con dieci rendimenti osservabili per entrambi i gruppi, senza rimpiazzare a posteriori i dati mancanti. Rendimenti lordi medi a 20 sedute, prima di costi e gestione del portafoglio.</p>"""
 t=pd.read_csv(O/'primi10.csv').query("confronto=='completi'")
 h+=tab(['Area','Lista','Mesi','A','Lista ridotta','Δ punti','Meglio / pari / peggio'],[[v.area,v.variante,v.mesi,pct(v.A),pct(v.filtrata),num(100*v.delta),f'{v.migliori} / {v.pari} / {v.peggiori}'] for v in t.itertuples()])
 h+="""<p>Tre date di riferimento con poche quotazioni coincidono con 2.456 delle 4.490 uscite dovute a Q. L’8 gennaio 2024 rimangono soltanto 18 ammessi. Nelle tre settimane anomale ricadono 2 dei 56 acquisti esclusi nel confronto con X su L. La coincidenza non misura il danno economico attribuibile ai dati.</p></section>
 <section id="regole"><h2>Come funziona il prototipo</h2><p>Ogni settimana ciascun ETF, anche se escluso, viene riletto fino alla chiusura precedente. Q richiede almeno 60 prezzi su 64, 55 rendimenti validi e prezzi agli estremi di ciascun orizzonte. D confronta il rendimento logaritmico a 5, 21 e 63 sedute con la volatilità giornaliera a 63 sedute moltiplicata per la radice dell’orizzonte.</p>
 <p>Per entrare occorre raggiungere 1,5 a 5 sedute oppure 1 a 21 o 63. Si esce dopo due letture valide con tutti i valori sotto 0,5 o subito alla perdita di Q. Un crollo della copertura della vigilia congela lo stato e sospende gli acquisti. L’esclusione vieta nuovi acquisti e incrementi. Vendite e stop restano attivi. Il rientro restituisce un permesso senza generare ordini.</p>
 <p>I segnali e i piani di ET201 sono congelati. Nel portafoglio la parte bloccata resta in cassa fino a una decisione ordinaria. Inizializzazione nel 2023, 148 verifiche settimanali, 34 mesi di performance. Capitale 10.000 €, quote intere, 1 € e 15 punti base per eseguito, stress a 30 punti base e ritardo di una seduta. Distribuzioni lorde separate. I controlli frazionari TR, EU e USA sono nell’archivio.</p><p class="foot">Catalogo retrospettivo e prezzi Xetra. Lo storico non prova che gli ETF fossero già trattabili su Trade Republic. Mancano eseguiti reali. Risultati simulati su un periodo già usato per la ricerca.</p></section></main>
 <script>
 const [etfs,weeks,states]="""+payload+""";
 const get=id=>document.getElementById(id),day=get('date'),mode=get('mode'),find=get('find');
 const labels=['In attesa','Ammesso','Ingresso','Rientro','Prima lettura debole','Uscita · due deboli','Uscita · dati','Dati insufficienti','Acquisti sospesi'];
 const it=x=>x.split('-').reverse().join('/');
 weeks.forEach((v,i)=>day.add(new Option(it(v[0]),i)));day.value=weeks.length-1;
 let rows=[];
 function render(){
 const w=Number(day.value),v=weeks[w],filter=mode.value,key=find.value.trim().toLowerCase();
 get('stat').textContent='Chiusure fino al '+it(v[1])+' · Q '+v[2]+' · D '+v[3]+' · Ingressi '+v[4]+' di cui '+v[5]+' rientri · Uscite '+v[6];
 get('alert').textContent=v[7]?'Acquisti sospesi per insufficiente copertura della vigilia.':v[8]?'Attenzione alla copertura anomala di una delle chiusure di riferimento.':'';
 rows=[];const table=get('result');table.replaceChildren();
 etfs.forEach((a,i)=>{let c=Number(states[w][i]),ok={D:c>=1&&c<=4,in:c==2||c==3,re:c==3,out:c==5||c==6,Q:c<=5,all:true}[filter];
 if(!ok||!a.join(' ').toLowerCase().includes(key))return;
 let row=[a[0],a[1],labels[c],a[2]];rows.push(row);
 const tr=document.createElement('tr');row.forEach(x=>{const td=document.createElement('td');td.textContent=x;tr.append(td)});table.append(tr)});
 get('match').textContent=rows.length+' ETF';
 }
 [day,mode,find].forEach(x=>x.oninput=render);render();
 get('dl').onclick=()=>{const v=weeks[Number(day.value)],clean=x=>'"'+(/^[=+@-]/.test(x)?"'":"")+x.replaceAll('"','""')+'"';
 let s=[['Lettura','Chiusura','Simbolo','ISIN','Stato D','Nome'],...rows.map(r=>[v[0],v[1],...r])].map(r=>r.map(clean).join(';')).join('\\r\\n');
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\\ufeff'+s],{type:'text/csv;charset=utf-8'}));a.download='TR_'+mode.value+'_'+v[0]+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 </script></html>"""
 Path('Perseo_ET202A.html').write_text(h)
if __name__=='__main__':run()
