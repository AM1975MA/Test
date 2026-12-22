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
   rows.append([x.variante,m,pct(x.cagr),pct(x.calo),num(x.sharpe),num(x.sortino),pct(x.esposizione),int(x.ordini_x),num(x.costi,0)+' €',str(int(x.superiori))+'/90' if x.variante!='A' else '—',num(100*x.delta) if x.variante!='A' else '—'])
 return tab(['Lista','Modello','CAGR','Calo max','Sharpe','Sortino','Investito','Ordini','Costi','Vittorie','Δ med. pp'],rows)
def run():
 a=np.load(T/'lista_TR.npz');d=pd.DatetimeIndex(a['dates']);ks=a['ks']
 tick=a['tickers'];f=pd.read_csv(T/'universo_TR.csv').fillna('');assert (f.ticker==tick).all()
 codes=f[['simbolo','ticker','nome']].values.tolist()
 series=pd.read_csv(O/'lista_settimane.csv').query("area=='TR'")
 days=[]
 for w,v in enumerate(series.itertuples()):
  assert str(d[ks[w]].date())==v.data
  days.append([v.data,v.vigilia,v.Q_acquistabili,v.B_acquistabili,v.B_entra,v.B_rientra,v.B_esce,v.sospesa,v.ultimo_esito])
 active=a['mask'][2,ks];q=a['Q']&~a['sospesa'][:,None]
 state=np.select([a['sospesa'][:,None],a['esce'][:,1]&~q,a['esce'][:,1],~q,a['rientra'][:,1],a['entra'][:,1],active,a['n']<12],[8,6,5,7,3,2,1,4],default=0)
 assert np.array_equal(active,(state>=1)&(state<=3))
 assert np.array_equal((state==5)|(state==6),a['esce'][:,1])
 ww=[''.join(map(str,row.tolist())) for row in state]
 payload=json.dumps([codes,days,ww,a['n'].tolist(),np.rint(a['score']*100000).astype(int).tolist()],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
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
 h="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET202B · Lista storica TR</title><style>"""+style+"""
 input,button{padding:10px;font:inherit;border:1px solid #96b0ba;border-radius:6px;max-width:100%}button{background:#08665d;color:white;cursor:pointer}#tbl{max-height:430px}#tbl th{position:sticky;top:0}#tbl td{text-align:left}#tbl td:last-child{white-space:normal;min-width:260px}#match{display:inline-block;margin:8px}#find{width:360px}.warntext{color:#963d01;font-weight:650}</style>
 <header><div><p>PERSEO　/　ET202B　·　22 DIC 2026</p><h1>La prevedibilità migliora i primi dieci. Quanto arriva al portafoglio?</h1><p>Simulazione TR dal 2 gennaio 2024 al 2 novembre 2026. Tutti i ticker restano osservati. La lista B aggiorna ogni settimana le ammissioni, poi il modello sceglie i titolari e ricalcola i pesi alle scadenze ordinarie.</p>
 <div class="cards"><div><b>679 su 1.848</b>ammessi medi TR</div><div><b>+1,65 punti</b>primi dieci a 20 sedute</div><div><b>77 su 90</b>panieri migliorati con X su P</div></div></div></header>
 <nav><a href="#conti">Esiti TR</a><a href="#rischio">Rischio e stabilità</a><a href="#verifica">Primi dieci</a><a href="#lista">Esplora la lista</a><a href="#regole">Metodo</a></nav>
 <main><section id="conti"><h2>Su TR il risultato dipende dai limiti di acquisto</h2><p><strong>A</strong> mantiene l’universo completo. <strong>R</strong> riprende la lista di rialzi D di ET202A e ricalcola la coppia. <strong>B</strong> ammette gli ETF per cui la posizione prevista in graduatoria ha mostrato un accordo positivo con quella poi osservata.</p>
 <p class="hint"><strong>Verdetto di ricerca</strong> · Conservare A. Monitorare B con X. Con il limite dell’1% il CAGR di X sale dal 57,63% al 62,74%. La volatilità e la dipendenza da pochi mesi rendono il vantaggio fragile. UNICA e UO peggiorano sul catalogo con entrambe le liste.</p>
 <h3>L · Acquisti entro il 5% del volume mediano precedente</h3>"""+table('L')+"""<h3>P · Limite all’1% e maggiorazione sulle vendite grandi</h3>"""+table('P')+"""
 <p class="foot">Catalogo TR, scenario base. Investito indica la quota media del patrimonio esposta subito dopo gli ordini di apertura. Le ultime due colonne riportano quanti dei 90 panieri battono A e la mediana delle differenze di CAGR in punti percentuali a parità di modello. I panieri condividono periodi e strumenti.</p>
 <h3>Che cosa cambia rispetto al veto di ET202A?</h3><p>Stessa lista basata sul rialzo. Sostituire gli esclusi ai piani ordinari porta il CAGR di X dal 40,98% al 34,38% su L e dal 41,83% al 30,20% su P. La riallocazione recupera capitale investito. Per X la qualità delle alternative resta insufficiente.</p></section>
 <section id="rischio"><h2>X con B · Dov’è il vantaggio?</h2><p>Le righe confrontano B e A sul catalogo. Il controllo di esposizione riduce ogni giorno la quota investita al minimo comune. Quello di rischio allinea la volatilità stimata sui rendimenti delle 63 sedute precedenti, dopo almeno 20 osservazioni. I due controlli sono separati. Le riscalature senza leva non comprendono ulteriori commissioni e servono alla diagnosi.</p>"""
 t=pd.read_csv(O/'parita.csv').query("scenario=='base' and modello=='X' and variante=='B' and controllo=='A'")
 h+=tab(['Conto','Confronto','Sedute','CAGR A','CAGR B','Δ punti','Vol. A','Vol. B'],[[r.conto,r.prova,r.sedute,pct(r.cagr0),pct(r.cagr1),num(100*r.delta),pct(r.vol0),pct(r.vol1)] for r in t.itertuples()])
 h+="""<p>Su P, nelle stesse 700 sedute, il vantaggio di +5,23 punti si trasforma in −1,28 a rischio stimato comparabile. La volatilità realizzata può ancora differire. Il massimo peggioramento del calo sotto stress arriva a 2,40 punti, oltre il limite di un punto.</p>
 <p>Escludendo il solo novembre 2025 dal confronto mensile su P, il saldo relativo cumulato di X con B scende da +9,45% a −1,09%. Escludendo i tre mesi più favorevoli scende a −14,51%. I piani restano quelli simulati. Le bande simultanee al 95% per B con X comprendono zero.</p>
 <h3>Stessa regola nei tre mercati</h3><p>Conti di controllo D2 a quote frazionarie, separati dalle ipotesi TR a quote intere. Scarti di CAGR di X con B rispetto ad A.</p>"""
 t=pd.read_csv(O/'confronti.csv').query("modello=='X' and variante=='B' and conto.str.startswith('D2')")
 h+=tab(['Area','Catalogo · punti','Mediana · punti','Panieri migliori'],[[m,num(100*g.iloc[0].delta),num(100*g.iloc[1].delta),str(g.iloc[1].superiori)+'/90'] for m,g in t.groupby('conto')])
 h+="""</section><section id="verifica"><h2>Dalla graduatoria ai due titolari</h2><p>Si scorrono gli ETF ammessi nell’ordine ORIG fino a dieci candidati. Rendimenti lordi medi a 20 sedute a pesi uguali sui mesi con tutti e dieci gli esiti in entrambi i gruppi. Gli esiti mancanti non vengono rimpiazzati. Il confronto con Q isola la prevedibilità dopo il controllo di qualità dei prezzi.</p>"""
 t=pd.read_csv(O/'lista_primi10.csv').query("confronto=='completi' and variante=='B'")
 h+=tab(['Area','Base','Mesi','Base a 20 sedute','B','Δ medio pp','Δ mediano pp','Meglio / pari / peggio'],[[v.area,v.controllo,v.mesi,pct(v.riferimento),pct(v.filtrata),num(100*v.delta),num(100*v.mediana),f'{v.migliori} / {v.pari} / {v.peggiori}'] for v in t.itertuples()])
 h+="""<p>Su TR la differenza B contro A resta +0,64 punti medi togliendo i tre mesi più favorevoli. Sui 34 mesi con gli esiti disponibili vale +1,16 punti. Sul gruppo complessivo degli ETF con dati adeguati, B perde invece 0,20 punti medi contro gli esclusi. L’interesse è concentrato nelle prime posizioni.</p><p>B modifica 18 dei 43 piani TR. Due titolari su due rientrano nei primi dieci di inizio mese solo in 14 piani. Il portafoglio applica anche priorità, pesi, stop e limiti di volume.</p></section>
 <section id="lista"><h2>Lista TR settimana per settimana</h2><p>In <b style="color:#627c94">grigio Q</b> gli ETF con prezzi sufficienti, in <b style="color:#08775d">verde B</b> quelli che superano anche la verifica di prevedibilità. La sospensione degli acquisti in due settimane conserva lo stato precedente.</p><div class="chart">"""+svg+"""</div>
 <div class="selector"><label>Prima seduta della settimana<select id="date"></select></label><label>Filtro della tabella<select id="mode"><option value="B">B · Ammessi</option><option value="in">B · Ingressi, inclusi i rientri</option><option value="re">B · Solo rientri</option><option value="out">B · Uscite</option><option value="Q">Q · Dati sufficienti</option><option value="all">Tutto il catalogo</option></select></label></div>
 <p id="stat" aria-live="polite"></p><p id="alert" class="warntext"></p>
 <label><input id="find" type="search" placeholder="Cerca per simbolo, ISIN o nome" aria-label="Cerca ETF"></label> <button id="dl">Esporta CSV</button><span id="match"></span>
 <div id="tbl" class="scroll"><table><thead><tr><th>Simbolo</th><th>ISIN</th><th>Stato B</th><th>Esiti</th><th>Punteggio</th><th>ETF</th></tr></thead><tbody id="result"></tbody></table></div><noscript>Per cercare i ticker apri il file in un browser con JavaScript. L'ultima lista è anche nel file ZIP.</noscript>
 <p class="foot">Ultima lettura del test il 26/10/2026, chiusure fino al 23/10. 968 ammessi, 19 rientri e 12 uscite. L’ultima apertura del 2 novembre serve per la valorizzazione. I simboli identificano le serie di prezzo del progetto.</p></section>
 <section id="regole"><h2>Regola e limiti</h2><p>La lista B misura l’accordo fra la graduatoria mensile del modello e i rendimenti relativi osservati a 20 sedute, dal 2020. I ranghi sono centrati e moltiplicati tra loro. Il punteggio è la somma dei prodotti pesati con emivita di 12 mesi, divisa per la somma dei pesi più 12. Serve un punteggio positivo con almeno 12 esiti maturati prima della lettura. Il punteggio non è una probabilità di rialzo.</p>
 <p>Q richiede almeno 60 prezzi su 64, 55 rendimenti validi e prezzi a 5, 21 e 63 sedute dalla vigilia. Per Q si scartano le sedute con copertura inferiore alla metà della mediana delle precedenti 20. Se manca la copertura della vigilia gli acquisti vengono sospesi. Un’uscita dalla lista blocca gli incrementi. Una lettura non genera ordini da sola.</p>
 <p>Capitale 10.000 €, quote intere, 1 € e 15 punti base per eseguito, stress a 30 punti base e ritardo di una seduta, slittamento sugli stop e dividendi lordi separati. I prezzi nominali di tutti i 291 ETF selezionati sono stati verificati sulle serie Xetra. Il catalogo è retrospettivo. Alcune vendite simulate superano i volumi osservati.</p><p class="foot">34 mesi già studiati. Nessuna prova di disponibilità storica o di eseguiti reali su Trade Republic. Ultima valorizzazione il 2 novembre 2026. La lista è esclusivamente storica.</p></section></main>
 <script>
 const [etfs,weeks,states,counts,scores]="""+payload+""";
 const get=id=>document.getElementById(id),day=get('date'),mode=get('mode'),find=get('find');
 const labels=['Punteggio ≤ 0','Ammesso','Ingresso','Rientro','Storico breve','Uscita · punteggio','Uscita · dati','Dati insufficienti','Acquisti sospesi'];
 const it=x=>x.split('-').reverse().join('/');
 weeks.forEach((v,i)=>day.add(new Option(it(v[0]),i)));day.value=weeks.length-1;
 let rows=[];
 function render(){
 const w=Number(day.value),v=weeks[w],filter=mode.value,key=find.value.trim().toLowerCase();
 get('stat').textContent='Chiusure fino al '+it(v[1])+' · Q '+v[2]+' · B '+v[3]+' · Ingressi '+v[4]+' di cui '+v[5]+' rientri · Uscite '+v[6];
 get('alert').textContent=v[7]?'Acquisti sospesi per insufficiente copertura della vigilia.':'Ultimo esito disponibile al '+it(v[8]);
 rows=[];const table=get('result');table.replaceChildren();
 etfs.forEach((a,i)=>{let c=Number(states[w][i]),ok={B:c>=1&&c<=3,in:c==2||c==3,re:c==3,out:c==5||c==6,Q:c<=5,all:true}[filter];
 if(!ok||!a.join(' ').toLowerCase().includes(key))return;
 let row=[a[0],a[1],labels[c],counts[w][i].toString(),(scores[w][i]/100000).toFixed(5).replace('.',','),a[2]];rows.push(row);
 const tr=document.createElement('tr');row.forEach(x=>{const td=document.createElement('td');td.textContent=x;tr.append(td)});table.append(tr)});
 get('match').textContent=rows.length+' ETF';
 }
 [day,mode,find].forEach(x=>x.oninput=render);render();
 get('dl').onclick=()=>{const v=weeks[Number(day.value)],clean=x=>'"'+(/^[=+@-]/.test(x)?"'":"")+x.replaceAll('"','""')+'"';
 let s=[['Lettura','Chiusura','Simbolo','ISIN','Stato B','Esiti','Punteggio','Nome'],...rows.map(r=>[v[0],v[1],...r])].map(r=>r.map(clean).join(';')).join('\\r\\n');
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\\ufeff'+s],{type:'text/csv;charset=utf-8'}));a.download='TR_'+mode.value+'_'+v[0]+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 </script></html>"""
 Path('Perseo_ET202B.html').write_text(h)
if __name__=='__main__':run()
