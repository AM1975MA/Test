from analisi import *
from html import escape
import sys,re
sys.path.insert(0,'et196')
from stile import style
def num(x,d=2):return f'{x:,.{d}f}'.replace(',',' ').replace('.',',').replace('-','−')
def pct(x):return num(x*100)+'%'
def tab(c,r):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in c)+'</tr></thead><tbody>'+''.join('<tr class="'+{'C':'good'}.get(str(x[0]),'')+'">'+''.join('<td>'+str(j)+'</td>' for j in x)+'</tr>' for x in r)+'</tbody></table></div>'
import json


def frame(n):return pd.read_csv(O/(n+'.csv'))
def pp(x):return ('+' if x>0 else '')+num(x*100)
def run():
 a=frame('metriche').query("gruppo=='catalogo' and scenario=='base'")
 b=frame('audit_soglie')
 def table(n):
  t=a[a.conto==n].copy()
  q=t.merge(b[b.conto==n][['variante','superiori','medianaDelta']],how='left')
  return tab(['X','CAGR','Calo max','Sharpe','Sortino','Ordini','Costi €','Migliori','Mediana Δ pp'],[[r.variante,pct(r.cagr),pct(r.calo),num(r.sharpe,3),num(r.sortino,3),int(r.ordini),num(r.costi,0),str(int(r.superiori))+'/90' if r.variante!='A' else '—',pp(r.medianaDelta) if r.variante!='A' else '—'] for r in q.itertuples()])
 p=frame('panieri_parita').query("controllo=='A'")
 dist=pd.read_csv(T/'panieri_dettaglio.csv').query("controllo=='A' and j<90")
 distdata={n+v+h:list(g.sort_values('delta').delta) for (n,v,h),g in dist.groupby(['conto','variante','prova'])}
 assert all(len(x)==90 for x in distdata.values()) and len(distdata)==32
 for r in p.itertuples():
  x=distdata[r.conto+r.variante+r.prova]
  assert sum(v>1.e-12 for v in x)==r.migliori and abs(np.median(x)-r.mediana)<1e-10
 m=frame('mesi')
 monthly={}
 for n,g in m.groupby('conto'):
  q=g.pivot(index='mese',columns='variante',values='rendimento')
  for v in 'BCDQ':
   monthly[n+v]=[[dt,float(x)] for dt,x in ((1+q[v])/(1+q.A)-1).items()]
 payload=json.dumps([distdata,monthly],separators=(',',':'))
 cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin')
 tick=np.load(T/'lista_TR.npz')['tickers']
 def code(j):
  row=cat.loc[tick[j]]
  return escape(str(row.symbol))+'<br><small>'+escape(tick[j])+'</small>'
 trades=pd.read_csv(T/'cambi.csv').query("area=='TR' and j==90")
 det=''
 for v in 'CD':
  t=trades[trades.variante==v]
  det+='<details><summary>'+v+' · '+str(len(t))+' proposte modificate</summary>'+tab(['Piano','Proposta di A','Sostituto','A a 20 sedute','Nuovo','Δ punti'],[[pd.Timestamp(x.data).strftime('%d/%m/%y'),code(x.originale),code(x.alternativa),pct(x.rA),pct(x.rNuovo),pp(x.delta)] for x in t.itertuples()])+'</details>'
 d2=frame('diretti').query("scenario=='base' and controllo=='A' and variante!='Q' and conto.str.startswith('D2')")
 h="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET203 · Le sostituzioni di X</title><style>"""+style+"""
 .picks{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}.plot{display:flex;align-items:stretch;gap:2px;height:176px;margin:12px 0;background:linear-gradient(transparent 49.6%,#8096a1 49.6%,#8096a1 50.4%,transparent 50.4%)}.plot i{flex:1;position:relative}.plot b{position:absolute;width:100%;left:0;border-radius:2px;background:#087d6a}.plot b.loss{background:#bf562a}.axis{display:flex;justify-content:space-between;color:#597080;font-size:13px}.stats b{font-size:clamp(17px,3vw,26px)}.stats{grid-template-columns:repeat(3,1fr)}.pos{color:#087d6a}.neg{color:#ad4620}small{color:#536e7c}.cards small{color:white}#omit td,#omit th{text-align:left}#omit td:last-child,#omit th:last-child{text-align:right}
 </style><header><div><p>PERSEO　/　ET203　·　22 DIC 2026</p><h1>Quando conviene cambiare un ETF?</h1>
 <p>La variante C di X usa la prevedibilità soltanto quando il modello deve già scegliere un sostituto. Nel conto più prudente migliora il rendimento, ma il vantaggio dipende da pochi mesi e dal rischio assunto.</p>
 <div class="cards"><div><b>+6,80 punti</b>CAGR di C contro A su P</div><div><b>76 su 90</b>panieri P migliorati</div><div><b>45 su 90</b>a pari rischio stimato</div></div></div></header>
 <nav><a href="#risultati">Risultati</a><a href="#panieri">90 panieri</a><a href="#mesi">Mesi decisivi</a><a href="#cambi">Sostituzioni</a><a href="#controlli">Tre aree</a></nav>
 <main><section id="risultati"><h2>Stesso modello, quattro regole</h2>
 <p><strong>A</strong> mantiene X originale. <strong>B</strong> sceglie i titolari fra gli ETF ammessi e controlla ogni acquisto. <strong>C</strong> usa la lista per il primo sostituto ammesso. <strong>D</strong> preferisce il secondo candidato solo se è ammesso e il primo è fuori lista. C e D conservano il titolare associato finché A conferma il codice originario. <strong>Q</strong> è il controllo separato sulla sola qualità dei dati.</p>
 <p>Catalogo TR, 10.000 euro dal 2 gennaio 2024 al 2 novembre 2026. Le ultime due colonne riportano quanti dei 90 panieri superano A e la mediana delle differenze di CAGR, in punti percentuali, calcolate paniere per paniere.</p>
 <h3>P · Acquisti entro l’1% del volume mediano precedente</h3>"""+table('P')+"""
 <h3>L · Acquisti entro il 5%</h3>"""+table('L')+"""
 <p class="hint"><strong>C è la prima candidata per una nuova prova TR.</strong> Rispetto a B su P guadagna 1,70 punti di CAGR sul catalogo, ma prevale solo in 48 panieri su 90. D ha Sharpe e Sortino leggermente migliori di C su P. Nel confronto diretto C supera D in 77 panieri su 90. Nessuna variante soddisfa tutti i criteri per la promozione.</p>
 <h3>Quanto pesano i volumi?</h3><p>Nel conto P il massimo rapporto fra quantità scambiata nello stesso giorno su un ETF e volume Xetra osservato è 7,6% per B e C, 38,4% per A e D. Nel conto L, il 3 giugno 2025, A e D arrivano rispettivamente al 193,4% e al 177,3%. Il massimo di C è 37,9%. Questi limiti riducono la fiducia nei risultati simulati.</p></section>
 <section id="panieri"><h2>Il vantaggio resiste a pari rischio?</h2><p>Modifica il conto, la variante o il confronto. Ogni barra mostra la differenza di CAGR contro A di un paniere, dal peggiore al migliore. I 90 panieri condividono date e strumenti.</p>
 <div class="picks"><label>Conto<select id="account"><option value="P">P · 1%</option><option value="L">L · 5%</option></select></label><label>Variante contro A<select id="variant"><option value="C">C · Sostituzioni</option><option value="D">D · Conferma</option><option value="B">B · Lista</option><option value="Q">Q · Qualità</option></select></label><label>Confronto<select id="test"><option value="effettivo">Simulazione base</option><option value="esposizione">Pari esposizione</option><option value="stesseDate">Base sulle 700 sedute</option><option value="rischio">Pari rischio stimato</option></select></label></div>
 <div class="stats" aria-live="polite"><div><b id="better">76/90</b>migliori</div><div><b id="median">+6,88</b>mediana in punti</div><div><b id="catalog">+6,80</b>catalogo in punti</div></div>
 <div class="plot" id="bars"></div><div class="axis"><span id="lo"></span><span>Zero sulla linea centrale</span><span id="hi"></span></div>
 <p class="foot">La quota investita si misura dopo gli ordini di apertura, prima degli stop. Il rischio è la volatilità stimata con i rendimenti delle 63 sedute precedenti dopo almeno 20 osservazioni. I confronti sono separati, al minimo comune fra i due conti, senza leva o costi aggiuntivi di riscalatura. La volatilità effettiva può differire.</p>
 <p>Su P, nelle stesse 700 sedute, il vantaggio di C passa da +6,98 a −2,14 punti di CAGR a pari rischio stimato. Con il solo controllo dell’esposizione, sulle 720 sedute, rimane +7,44 punti. Il risultato a pari rischio sul catalogo resta negativo anche usando finestre di 21 e 126 sedute.</p></section>
 <section id="mesi"><h2>Quali mesi fanno la differenza?</h2><p id="subtitle"></p><div id="monthbars" class="plot"></div><div class="axis"><span>Gen 2024</span><span>Gen 2025</span><span>Gen 2026</span><span>Ott 2026</span></div>
 <p class="foot">Vantaggio mensile relativo della variante nel conto selezionato, sempre nello scenario base. Il rapporto fra i fattori di crescita misura il saldo cumulato contro A. Il calcolo mantiene le decisioni originali e neutralizza i mesi più favorevoli uno alla volta. I valori sono cumulati, non annualizzati.</p>
 <div class="scroll"><table id="omit"><thead><tr><th>Omissioni</th><th>Mesi esclusi</th><th>Saldo relativo</th></tr></thead><tbody id="omitbody"></tbody></table></div>
 <p>C su P conserva un vantaggio del 3,08% senza novembre 2025. Togliendo anche gennaio 2026 perde il 3,65%. Senza i tre mesi più favorevoli perde il 9,09%. Sullo stesso conto D perde il 5,65% senza i suoi tre mesi migliori. È l’unica soglia economica fallita da C e D su P.</p></section>
 <section id="cambi"><h2>Dal segnale al sostituto</h2><p>Su 43 piani TR, A conferma 22 posizioni e propone 64 ingressi. C cambia 19 proposte, D ne cambia 10. Entrambe conservano i 22 titolari associati. Tutte e tre cambiano coppia in 41 piani. Il filtro modifica soprattutto chi entra.</p>
 <p>Confronto lordo a 20 sedute fra i due ETF alla data della proposta. C migliora 9 volte su 19 e perde in media 0,05 punti. D migliora 5 volte su 10 e guadagna 1,22 punti medi. Senza il 2 aprile 2026, D perde 2,24 punti. Il portafoglio applica anche pesi, costi e stop.</p>"""+det+"""
 <h3>La sola qualità dei dati</h3><p>Q non cambia le coppie del catalogo TR. In P guadagna solo 0,36 punti di CAGR nello scenario base. Nella diagnosi a pari rischio mostra +2,22 punti, ma neutralizzando marzo–giugno 2026 il saldo relativo cumulato sul resto della finestra è vicino a zero. Si tratta di una verifica esplorativa.</p></section>
 <section id="controlli"><h2>La stessa regola su tre mercati</h2><p>Conti D2 frazionari, separati dalle condizioni TR a quote intere. Scarti di CAGR contro A.</p>"""
 h+=tab(['Area','Variante','Catalogo · punti','Mediana · punti','Panieri migliori'],[[r.conto[3:],r.variante,pp(r.delta),pp(r.mediana),str(r.migliori)+'/90'] for r in d2.itertuples()])
 h+="""<h3>Limiti della verifica</h3><p>Il catalogo è ricostruito a posteriori e le date sono già state utilizzate nella ricerca. Le bande simultanee al 95% comprendono zero per tutti i confronti. Nessun aggiornamento operativo. Mancano quotazioni e registri di esecuzione reali di Trade Republic.</p>
 <p class="foot">Le liste usano esiti conclusi prima della lettura e conservano tutti i ticker nell’analisi. Conti L e P con quote intere, commissione 1 € e 15 punti base per eseguito, slittamento sugli stop, in P maggiorazione sulle vendite grandi. Stress a 30 punti base, ritardo di una seduta e combinazione dei due. Dividendi lordi separati. Patrimonio prima delle imposte. Controlli indipendenti su 9.100 percorsi.</p></section></main>
 <script>
 const [pan,monthly,full]="""+payload[:-1]+','+json.dumps({r.conto+r.variante+r.prova:r.catalogo for r in p.itertuples()})+"""];
 const el=id=>document.getElementById(id);
 function fmt(x){return (x>0?'+':'')+(100*x).toFixed(2).replace('.',',')}
 function plot(id,a,labels,unit){
  const scale=Math.max(...a.map(Math.abs),.000001),box=el(id);box.replaceChildren();
  a.forEach((v,i)=>{const slot=document.createElement('i'),b=document.createElement('b');
   slot.title=labels[i]+' · '+fmt(v)+unit;b.style.height=48*Math.abs(v)/scale+'%';if(v<0){b.style.top='50%';b.className='loss'}else b.style.bottom='50%';slot.append(b);box.append(slot)});
 }
 function draw(){
  const n=el('account').value,v=el('variant').value,k=n+v+el('test').value,a=pan[k];
  el('better').textContent=a.filter(x=>x>1e-12).length+'/90';el('median').textContent=fmt((a[44]+a[45])/2);el('catalog').textContent=fmt(full[k]);
  plot('bars',a,a.map((_,i)=>'Posizione '+(i+1)),' pp');el('lo').textContent='Min '+fmt(a[0]);el('hi').textContent='Max '+fmt(a[89]);
  const m=monthly[n+v];el('subtitle').textContent='Conto '+n+' · '+v+' rispetto ad A · 34 mesi';
  plot('monthbars',m.map(t=>t[1]),m.map(t=>t[0]),'%');
  const best=m.filter(t=>t[1]>0).sort((a,b)=>b[1]-a[1]);let body=el('omitbody');body.replaceChildren();
  for(let i=0;i<=3;i++){
   const omit=best.slice(0,i),val=m.filter(t=>!omit.includes(t)).reduce((acc,t)=>acc*(1+t[1]),1)-1;
   let tr=document.createElement('tr');[i,omit.map(x=>x[0]).join(' · ')||'Nessuno',fmt(val)+'%'].forEach((x,j)=>{const td=document.createElement('td');td.textContent=x;if(j==2)td.className=val<0?'neg':'pos';tr.append(td)});body.append(tr)
  }
 }
 for(const id of ['account','variant','test'])el(id).onchange=draw;draw()
 </script></html>"""
 Path('Perseo_ET203.html').write_text(h)
if __name__=='__main__':run()
