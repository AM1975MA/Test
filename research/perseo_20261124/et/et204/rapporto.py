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
 b=frame('audit_preferenza')
 def table(n):
  t=a[a.conto==n].merge(b.query('conto==@n'),on=['conto','variante'])
  return tab(['Variante','CAGR','Calo max','Vol. annua','Sharpe','Sortino','Ordini','Costi¹' if n in ('P','L') else 'Costi D2'],[[r.variante,pct(r.cagr),pct(r.calo),pct(r.vol),num(r.sharpe,3),num(r.sortino,3),int(r.ordini),num(r.costi,0)] for r in t.itertuples()])
 p=frame('panieri_parita').query("controllo=='A'")
 dist=pd.read_csv(T/'panieri_dettaglio.csv').query("controllo=='A' and j<90")
 distdata={n+v+h:list(g.sort_values('delta').delta) for (n,v,h),g in dist.groupby(['conto','variante','prova'])}
 assert all(len(x)==90 for x in distdata.values()) and len(distdata)==24
 for r in p.itertuples():
  x=distdata[r.conto+r.variante+r.prova]
  assert sum(v>1.e-12 for v in x)==r.migliori and abs(np.median(x)-r.mediana)<1e-10
 m=frame('mesi')
 monthly={}
 for n,g in m.groupby('conto'):
  q=g.pivot(index='mese',columns='variante',values='rendimento')
  for v in 'CVF':
   monthly[n+v]=[[dt,float(x)] for dt,x in ((1+q[v])/(1+q.A)-1).items()]
 payload=json.dumps([distdata,monthly],separators=(',',':'))
 q=frame('audit_soglie').query("conto=='P'")
 sens=tab(['Contro A','Base','30 pb','+1 seduta','Entrambi','Senza 3²'],[[r.variante,*map(pp,[r.delta,r.deltaCosto,r.deltaRitardo,r.deltaCongiunto]),pct(r.senza3)] for r in q.itertuples()])
 ranges=frame('bande').query("conto=='P' and blocco==6")
 span=tab(['Variante','Gruppo','Scarto','Limite inf.','Limite sup.'],[[r.variante,r.gruppo,pp(r.delta),pp(r.basso),pp(r.alto)] for r in ranges.itertuples()])
 basket=frame('metriche').query("gruppo=='panieri' and scenario=='base' and conto=='P'")
 summary=tab(['Mediane P','CAGR','Calo max','Sharpe','Sortino'],[[r.variante,pct(r.cagr),pct(r.calo),num(r.sharpe,3),num(r.sortino,3)] for r in basket.itertuples()])
 h="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET204 · Il rischio di X+C</title><style>"""+style+"""
 .picks{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}.plot{display:flex;align-items:stretch;gap:2px;height:176px;margin:12px 0;background:linear-gradient(transparent 49.6%,#8096a1 49.6%,#8096a1 50.4%,transparent 50.4%)}.plot i{flex:1;position:relative}.plot b{position:absolute;width:100%;left:0;border-radius:2px;background:#087d6a}.plot b.loss{background:#bf562a}.axis{display:flex;justify-content:space-between;color:#597080;font-size:13px}.stats b{font-size:clamp(17px,3vw,26px)}.stats{grid-template-columns:repeat(3,1fr)}.pos{color:#087d6a}.neg{color:#ad4620}small{color:#536e7c}.cards small{color:white}#omit td,#omit th{text-align:left}#omit td:last-child,#omit th:last-child{text-align:right}
 .stats div{min-width:0}.stats b{font-size:clamp(16px,3vw,26px)}.picks select{width:100%;margin-top:5px}.foot{font-size:14px;color:#496374}summary{cursor:pointer;font-weight:650}details{margin-top:16px}
 </style><header><div><p class="tag">PERSEO　/　ET204　·　22 DIC 2026</p><h1>Quanto costa ridurre il rischio di X+C?</h1>
 <p>Sul conto prudente TR il limite di volatilità riduce il calo massimo dal 17,14% al 14,23%. Il rendimento annuo composto scende dal 64,43% al 40,76%. Il peso aggiuntivo dato ai segnali più affidabili cambia poco il risultato.</p>
 <div class="cards"><div><b>−2,91 punti</b>Calo massimo di V rispetto a C</div><div><b>−23,68 punti</b>CAGR di V rispetto a C</div><div><b>0 su 90</b>Panieri in cui V supera C</div></div></div></header>
 <nav><a href="#risultati">Conti TR</a><a href="#rischio">Esposizione</a><a href="#panieri">90 panieri</a><a href="#mesi">Mesi decisivi</a><a href="#controlli">Tre aree</a><a href="#metodo">Metodo</a></nav>
 <main><section id="risultati"><p class="tag">01 · 2 gennaio 2024 – 2 novembre 2026</p><h2>TR · Catalogo completo</h2>
 <p><b>A</b> è X originale. <b>C</b> usa la lista dinamica solo per sostituire un ETF quando X cambia titolare. <b>V</b> applica a C un limite di volatilità prevista del 20%. <b>F</b> ripesa prima i titolari secondo l’affidabilità storica e applica lo stesso limite. Tutti gli ETF restano disponibili per l’apprendimento.</p>
 <h3>P · Acquisti fino all’1% del volume mediano precedente</h3>"""+table('P')+"""
 <h3>L · Acquisti fino al 5%</h3>"""+table('L')+"""
 <p class="foot">¹ Costi cumulati in euro su conti simulati da 10.000 euro. Volatilità giornaliera annualizzata e calo massimo esposto in valore assoluto. Sharpe e Sortino da 34 rendimenti mensili con soglia zero. Gli ordini sono eseguiti simulati. Su L, A precede C sul catalogo.</p>
 <h3>Quanto regge il vantaggio rispetto a X?</h3>"""+sens+"""
 <p class="foot">Differenze di CAGR in punti percentuali su P. ² Ultima colonna in percentuale cumulata relativa dopo avere neutralizzato i tre mesi più favorevoli a ciascuna variante contro A. Nessuna supera tutti i criteri.</p></section>
 <section id="rischio"><p class="tag">02 · Conto P</p><h2>Il taglio pesa di più nei rialzi</h2>
 <p>Nei 23 mesi positivi di C, V investe in media il 59,05% contro il 74,51% di C. Negli 11 mesi negativi la distanza si riduce a 65,71% contro 72,46%. I mesi sono classificati solo a posteriori. La minore esposizione protegge nelle discese ma limita la partecipazione ai rialzi.</p>
 """+tab(['Mesi secondo C','N.','Media C','Media V','Media F'],[['Positivi',23,'+8,71%','+5,94%','+5,96%'],['Negativi',11,'−4,06%','−2,96%','−3,00%']])+"""
 <p>Al primo giorno di 23 piani TR su 43 la volatilità stimata richiede di ridurre il capitale. Se si uniforma a posteriori l’esposizione giornaliera di C e V, il divario di CAGR fra V e C passa da −23,68 a −0,81 punti. Confrontando invece il rischio stimato su 700 sedute, V rimane indietro di 4,10 punti. Sono diagnosi separate senza nuovi costi.</p>
 <p><b>Interazione con le protezioni.</b> Il motore pesa anche lo scarto di apertura usato per rilevare gli shock. Sui 90 panieri i segnali scendono da 413 a 55 con V e F. Il catalogo passa da uno a zero. La regola di protezione rimane uguale, ma cambia la frequenza di attivazione. Questa prova non isola quanto rendimento dipenda da questo effetto.</p></section>
 <section id="panieri"><p class="tag">03 · Distribuzione</p><h2>Come cambia il risultato nei 90 panieri?</h2>"""+summary+"""
 <p>Su P, V e F perdono rispetto a C in tutti i panieri. Lo scarto mediano è di −19,09 e −19,37 punti annui. F precede V in 43 panieri. Le mediane dei singoli modelli differiscono dalla mediana degli scarti calcolati a coppie.</p>
 <h3>Scarto di CAGR rispetto ad A, in punti</h3>
 <div class="picks"><label>Conto<select id="account"><option value="P">P · 1%</option><option value="L">L · 5%</option></select></label><label>Variante contro A<select id="variant"><option value="C">C · Sostituzioni</option><option value="V">V · Volatilità</option><option value="F">F · Affidabilità e volatilità</option></select></label><label>Confronto<select id="test"><option value="effettivo">Simulazione base</option><option value="esposizione">Pari esposizione</option><option value="stesseDate">Base sulle 700 sedute</option><option value="rischio">Pari rischio stimato</option></select></label></div>
 <div class="stats" aria-live="polite"><div><b id="better">76/90</b>migliori</div><div><b id="median">+6,88</b>mediana in punti</div><div><b id="catalog">+6,80</b>catalogo in punti</div></div>
 <div class="plot" id="bars"></div><div class="axis"><span id="lo"></span><span>Zero sulla linea centrale</span><span id="hi"></span></div>
 <p class="foot">La quota investita si misura dopo gli ordini di apertura, prima degli stop. Il rischio è la volatilità stimata con i rendimenti delle 63 sedute precedenti dopo almeno 20 osservazioni. I confronti sono separati, al minimo comune fra i due conti, senza leva o costi aggiuntivi di riscalatura. La volatilità effettiva può differire.</p>
 <noscript>Attiva JavaScript per esplorare i grafici. La vista iniziale confronta C con A sul conto P.</noscript></section>
 <section id="mesi"><h2>Quali mesi fanno la differenza?</h2><p id="subtitle"></p><div id="monthbars" class="plot"></div><div class="axis"><span>Gen 2024</span><span>Gen 2025</span><span>Gen 2026</span><span>Ott 2026</span></div>
 <p class="foot">Vantaggio mensile relativo della variante nel conto selezionato, sempre nello scenario base. Il rapporto fra i fattori di crescita misura il saldo cumulato contro A. Il calcolo mantiene le decisioni originali e neutralizza i mesi più favorevoli uno alla volta. I valori sono cumulati, non annualizzati.</p>
 <div class="scroll"><table id="omit"><thead><tr><th>Omissioni</th><th>Mesi esclusi</th><th>Saldo relativo</th></tr></thead><tbody id="omitbody"></tbody></table></div>
 <p>Per C su P, il +12,71% relativo scende a −9,09% escludendo novembre 2025, gennaio e aprile 2026. Sottraendo gli stessi mesi a tutti i panieri, 53 su 90 restano positivi. Escludendo i tre mesi migliori di ciascun paniere, la mediana dei saldi scende al −7,57%.</p></section>
 <section id="controlli"><p class="tag">04 · Trasferibilità</p><h2>Conti frazionari D2 separati</h2><p>Le due modifiche riducono il CAGR di C su tutti e tre i cataloghi. V e F superano C in 0 e 0 panieri TR, 0 e 0 EU, 6 e 10 USA. I conti D2 servono al confronto geografico e seguono il motore frazionario di ET195. Costi in unità del rispettivo conto.</p>
 """+''.join('<h3>'+n[3:]+'</h3>'+table(n) for n in ('D2_TR','D2_EU','D2_USA'))+"""
 <h3>Incertezza dello scarto su P</h3>"""+span+"""
 <p class="foot">Bande simultanee al 95% in punti di CAGR contro A. 12.000 ricampionamenti a blocchi circolari di sei mesi sulle 12 differenze L e P. Ogni calendario è comune ai panieri, che condividono molte osservazioni. Tutte le bande principali includono zero. Le bande non correggono per le scelte fatte negli studi precedenti.</p></section>
 <section id="metodo"><p class="tag">05 · Protocollo e limiti</p><h2>Nessuna promozione operativa</h2>
 <p>UNICA resta il riferimento di progetto. X e X+C restano in osservazione. L’esito suggerisce di separare la misura dello shock dalla dimensione effettiva della posizione e di verificare le uscite su date nuove.</p>
 <details open><summary>Disponibilità dei dati e vincoli di conto</summary><p>Stesso storico già osservato in ET203. Prezzi Xetra nominali per L e P, quote intere, distribuzioni lorde in credito separato, 1 euro e 15 punti base per eseguito. Mediana dei volumi sulle 20 sedute precedenti. P aggiunge 50 punti base sulle vendite oltre il 5%. Slittamento sugli stop. Cassa infruttifera.</p>
 <p>Le uscite simulate possono superare i volumi disponibili. Con A questo accade in 15 panieri P e sul catalogo L. C, V e F arrivano fino al 75% del volume giornaliero nei panieri P. Universo retrospettivo, nessun eseguito reale TR. I tassi osservati non sono previsioni.</p></details>
 <details><summary>Regola per i pesi e verifiche</summary><p>A ogni piano si usano le ultime 63 variazioni logaritmiche dei prezzi rettificati fino alla vigilia. La stima viene congelata fino al piano successivo. Sotto 45 osservazioni valide si dimezzerebbe la posizione, evento mai osservato. V scala i pesi senza leva. F moltiplica ogni peso per un fattore tra 0,8 e 1,2 secondo il rango del punteggio storico ET202B, normalizza e applica il limite di V. Ultima lettura settimanale valida, almeno 12 esiti maturati, peso neutro se manca il dato. Nessun nuovo calendario di acquisto.</p>
 <p>Il piano richiedeva almeno un punto annuo sul catalogo contro A, 46 panieri in vantaggio, al massimo un punto di calo aggiuntivo per scenario, tenuta nei tre stress e saldo positivo senza tre mesi. Le modifiche dovevano inoltre ridurre calo e volatilità e migliorare quel saldo rispetto a C. Controlli indipendenti su 111 piani e 7.280 percorsi simulati.</p></details></section></main>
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
 Path('Perseo_ET204.html').write_text(h)
if __name__=='__main__':run()
