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
  return tab(['Variante','CAGR','Calo max','Vol. annua','Sharpe','Sortino','Ordini','Costi €'],[[r.variante,pct(r.cagr),pct(r.calo),pct(r.vol),num(r.sharpe,3),num(r.sortino,3),int(r.ordini),num(r.costi,0)] for r in t.itertuples()])
 payload={}
 for n in ['P','L','D2_TR','D2_EU','D2_USA']:
  t,_,_,_=load(n)
  for s,l in enumerate(sc):
   for j,k in [(3,2),(1,4),(3,1),(1,0)]:
    dx=t[j,:,0,s,0]-t[k,:,0,s,0]
    dy=t[k,:,0,s,1]-t[j,:,0,s,1]
    vals=np.stack([dx,dy],1)*100
    key=n+l+variants[j]+variants[k]
    payload[key]=[np.round(vals,7).tolist(),int(sum(dx[:90]>1e-12)),int(sum(dy[:90]>1e-12)),int(sum((dy[:90]>1e-12)&(dx[:90]>1e-12))),float(np.median(dx[:90])*100),float(np.median(dy[:90])*100)]
 assert len(payload)==80 and payload['PbaseSV'][1:4]==[48,70,44]
 days=frame('check_shock_date').query("area=='TR' and ritardo==0")
 timeline=tab(['Piano TR','Rilevatore V','Rilevatore C','Aggiunti'],[[pd.Timestamp(x.piano).strftime('%d/%m/%Y'),x.shockPanieriV,x.shockPanieriC,x.differenzePanieri] for x in days.itertuples()])
 stress=frame('rischio').query("conto=='P' and variante=='S' and controllo=='V'")
 shocks=tab(['Scenario P','Δ CAGR','Δ calo max','Mediana Δ CAGR','CAGR migliore','Calo minore'],[[lab,pp(x.cagr),pp(x.calo),pp(x.mediana),x.migliori,x.menoCalo] for lab,x in zip(['Base','30 pb','+1 seduta','Entrambi'],stress.itertuples())])
 h="""<!DOCTYPE html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET205 · Allarmi ed esposizione</title><style>"""+style+"""
 .controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:16px;margin:18px 0}.controls select{display:block;width:100%;margin-top:5px;font:inherit;padding:8px}.stats{grid-template-columns:repeat(3,minmax(0,1fr))}.stats b{font-size:clamp(18px,3vw,26px)}.foot{font-size:14px;color:#496374}summary{cursor:pointer;font-weight:650}details{margin-top:18px}.range{background:#edf1f3;border-radius:4px;height:20px;overflow:hidden;display:flex;margin:14px 0}.range i{height:100%;background:#c26538}.range i+i{background:#087966}.legend{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-weight:650;font-size:14px}.legend span:first-child{color:#a8491a}.legend span+span{color:#076654}#cloud{width:100%;max-width:780px;margin:auto;display:block}#cloud text{font:14px system-ui;fill:#315364}.stats div{min-width:0}#detail{font-size:15px;min-height:44px;background:#edf5f4;padding:10px;border-radius:4px}#msg{font-weight:550;margin-top:12px}#cloud circle{cursor:pointer}#cloud circle:hover{stroke:#172e3b;stroke-width:2px}svg{overflow:visible}
 </style><header><div><p class="tag">PERSEO　/　ET205　·　22 DIC 2026</p><h1>Ripristinare gli allarmi cambia il risultato?</h1>
 <p>Sul catalogo TR prudente recuperiamo lo 0,46% del divario di rendimento. Quasi tutta la perdita di crescita annua resta quando si investe meno, anche usando gli allarmi originali.</p>
 <div class="cards"><div><b>+0,11 punti</b>CAGR recuperato su P</div><div><b>70 su 90</b>Panieri P con calo minore</div><div><b>0 su 90</b>Panieri P che recuperano metà del divario</div></div></div></header>
 <nav><a href="#prova">Esperimento</a><a href="#conti">Conti TR</a><a href="#panieri">90 panieri</a><a href="#aprile">Aprile 2025</a><a href="#limiti">Decisione</a></nav>
 <main><section id="prova"><p class="tag">01 · Conto P, 2 gennaio 2024 – 2 novembre 2026</p><h2>Due scelte indipendenti</h2>
 <p>X+C consulta la lista dinamica solo quando X deve sostituire un ETF. Tutto l’universo rimane disponibile per le stime. ET205 conserva i titolari e incrocia due scelte. Quanto capitale investire? Con quali pesi calcolare il segnale di shock sistemico?</p>
 """+tab(['Pesi investiti','Allarmi originali C','Allarmi ridotti V'],[['Originali','C · 64,43%','T · 64,42%'],['Ridotti','S · 40,87%','V · 40,76%']])+"""
 <p class="foot">CAGR del catalogo. Il limite di V riduce i pesi di piano se la volatilità stimata supera il 20% annuo. S mantiene esattamente i pesi di V. T è la controprova inversa.</p>
 <h3>Come si spiegano i 23,68 punti persi tra C e V?</h3>
 <div class="range" role="img" aria-label="Il 99,54% del divario resta a parità di allarmi"><i style="width:99.54466%"></i><i style="width:0.45534%"></i></div><div class="legend"><span>23,57 punti · minore esposizione</span><span>0,11 punti · allarmi modificati</span></div>
 <p>Passando da C a S cambia solo il dimensionamento iniziale. Da S a V cambia solo il rilevatore. Gli effetti includono tutte le successive decisioni del motore. Con i pesi pieni, passare da T a C aggiunge 0,015 punti di CAGR. L’interazione fra i due fattori è di 0,093 punti.</p>
 <p>Con 10.000 euro iniziali, V chiude a 26.347,13 euro e S a 26.404,35 euro. La differenza è di <b>57,22 euro</b>. C chiude a 40.931,72 euro. Questi sono importi simulati.</p></section>
 <section id="conti"><p class="tag">02 · Quote intere</p><h2>Risultati sui due conti TR</h2>
 <p>A è X originale. P ammette acquisti fino all’1% del volume mediano precedente su 20 sedute e applica una maggiorazione di 50 punti base sulle vendite grandi. L ammette acquisti fino al 5%.</p>
 <h3>P · Prudente</h3>"""+table('P')+"""<h3>L · Limite al 5%</h3>"""+table('L')+"""
 <p class="foot">Calo massimo espresso come perdita positiva, volatilità annualizzata giornaliera. Sharpe e Sortino mensili annualizzati a soglia zero. Costi di negoziazione cumulati. Gli ordini sono eseguiti simulati.</p>
 <h3>S rispetto a V · sensibilità ai costi e ai tempi</h3>"""+shocks+"""
 <p class="foot">Scarti in punti percentuali, poi conteggi su 90 panieri. Un valore negativo nella colonna del calo indica una perdita massima inferiore. Le bande simultanee al 95% per lo scarto di CAGR su P vanno da −0,09 a +0,31 punti sul catalogo e da −0,72 a +1,36 sulla mediana degli scarti appaiati. Entrambe comprendono zero.</p></section>
 <section id="panieri"><p class="tag">03 · Confronto interattivo</p><h2>Rendimento e protezione sui 90 panieri</h2>
 <div class="controls"><label>Conto<select id="account"><option value="P">TR · P</option><option value="L">TR · L</option><option value="D2_TR">TR · D2</option><option value="D2_EU">EU · D2</option><option value="D2_USA">USA · D2</option></select></label>
 <label>Confronto<select id="pair"><option value="SV">S contro V</option><option value="CT">C contro T</option><option value="SC">S contro C</option><option value="CA">C contro A</option></select></label>
 <label>Scenario<select id="scenario"><option value="base">Base</option><option value="costo">Costo 30 pb</option><option value="ritardo">+1 seduta</option><option value="congiunto">Entrambi</option></select></label></div>
 <div class="stats" aria-live="polite"><div><b id="better">48/90</b>CAGR migliore</div><div><b id="safer">70/90</b>Calo minore</div><div><b id="both">44/90</b>Entrambi</div></div>
 <p id="msg"></p><svg id="cloud" viewBox="0 0 640 352" role="img" aria-label="Distribuzione dei 90 panieri per scarto di rendimento e calo massimo"></svg>
 <p id="detail">I punti in alto a destra migliorano su entrambi i criteri. Seleziona un punto per il dettaglio.</p>
 <p class="foot">Ogni punto rappresenta un paniere. Il rombo indica il catalogo. In alto il calo si riduce, a destra cresce il CAGR. Scarti in punti percentuali. Le scale si adattano alla selezione e i punti coincidenti si sovrappongono. La mediana degli scarti tra coppie può differire dalla differenza fra mediane.</p>
 <noscript>Attiva JavaScript per esplorare i singoli panieri.</noscript>
 <h3>Controlli frazionari D2 · S contro V, scenario base</h3>
 """+tab(['Area','Allarmi V → S','Panieri con ordini diversi','CAGR migliore','Calo minore'],[['TR','55 → 413',86,54,70],['EU','190 → 190',0,0,0],['USA','227 → 360',54,19,8]])+"""
 <p>In Europa i segnali sono identici. Negli Stati Uniti cambiano in 82 panieri e producono ordini diversi in 54. Il catalogo americano registra un allarme aggiuntivo senza modifiche agli ordini. I conti frazionari hanno una storia e condizioni diverse da P e L.</p></section>
 <section id="aprile"><p class="tag">04 · Concentrazione</p><h2>Quanto dipende da aprile 2025?</h2>
 <p>Su TR i 358 allarmi aggiuntivi riguardano 12 date e 86 panieri. Il 57,82% cade il 4, l’8 e il 10 aprile 2025. Sul catalogo cambia un solo allarme, l’8 aprile. Il divario ponderato del 7 aprile è −4,61% con i pesi originali e −2,51% con quelli ridotti. Il 9 aprile V acquista per 1.853,46 euro e S per 735,04. Entrambe chiudono le posizioni in stop e S risparmia 12,56 euro nella seduta. Il patrimonio diverge il 10 aprile.</p>
 """+tab(['Allarmi originali ripristinati','Δ CAGR catalogo','Mediana Δ CAGR','CAGR migliore','Calo minore','Entrambi'],[['Tutti','+0,108','+0,319',48,70,44],['Solo sulle tre date','+0,108','+0,413',71,64,64],['Solo sulle altre date','0,000','0,000',29,29,14]])+"""
 <p class="foot">Scarti in punti contro V sul conto P. Diagnosi successiva con date scelte dopo aver visto i casi. Si ricalcolano gli ordini mantenendo tutte le sedute. I due percorsi non sono sommabili. La concentrazione osservata non permette di scegliere in anticipo gli allarmi utili.</p>
 <details><summary>Conteggi per data sui panieri TR</summary>"""+timeline+"""</details></section>
 <section id="limiti"><p class="tag">05 · Decisione</p><h2>X+C rimane in osservazione</h2>
 <p>S recupera meno dell’1% del divario su P in ogni scenario. Anche ripristinando gli allarmi, S resta sotto C in tutti i panieri P. Senza i tre mesi più favorevoli contro A il saldo relativo cumulato di C è −9,09%, quello di S −35,26%. Nessuna promozione. UNICA resta il riferimento di progetto e non è stata ricalcolata in ET205.</p>
 <p>Prezzi nominali Xetra, distribuzioni lorde in credito separato, cassa infruttifera, 1 euro e 15 punti base per eseguito nello scenario base, slittamento sugli stop. Su P gli scambi simulati raggiungono il 75% del volume giornaliero in alcuni panieri S e V. Con A superano l’intero volume in 15 panieri. Nessun eseguito reale Trade Republic.</p>
 <p class="foot">34 mesi già osservati e cataloghi retrospettivi. I panieri condividono strumenti e date. Bande da 12.000 ricampionamenti comuni a blocchi circolari di sei mesi, con sensibilità a tre e dodici. Verifiche indipendenti dei segnali e dei conti su 9.100 percorsi principali. La prova di aprile è un approfondimento successivo.</p></section></main>
 <script>
 const D="""+json.dumps(payload,separators=(',',':'))+""";
 const el=id=>document.getElementById(id);
 function fmt(x){return (x>0?'+':'')+x.toFixed(2).replace('.',',')}
 function draw(){
  const [a,b,s,k,x,y]=D[el('account').value+el('scenario').value+el('pair').value];
  el('better').textContent=b+'/90';el('safer').textContent=s+'/90';el('both').textContent=k+'/90';
  el('msg').textContent='Mediana degli scarti · CAGR '+fmt(x)+' punti, riduzione del calo '+fmt(y)+' punti.';
  const plot=el('cloud');plot.replaceChildren();
  function add(tag,attrs,t){const o=document.createElementNS('http://www.w3.org/2000/svg',tag);for(let z in attrs)o.setAttribute(z,attrs[z]);if(t)o.textContent=t;plot.append(o);return o}
  const rx=Math.max(.1,...a.map(v=>Math.abs(v[0])))*1.05,ry=Math.max(.1,...a.map(v=>Math.abs(v[1])))*1.05;
  add('rect',{x:320,y:32,width:247,height:140,fill:'#ecf7f2'});
  add('path',{d:'M73 172 H567 M320 32 V312',stroke:'#7c94a3',fill:'none'});
  [[320,20,'Calo minore '+fmt(ry)],[320,338,'Calo maggiore '+fmt(-ry)],[36,176,fmt(-rx)],[604,176,fmt(rx)],[510,305,'CAGR maggiore →']].forEach(([u,v,t])=>add('text',{x:u,y:v,'text-anchor':'middle'},t));
  function describe(i){let [u,v]=a[i];el('detail').textContent=(i===90?'Catalogo':'Paniere '+(i+1))+' · CAGR '+fmt(u)+' punti · Riduzione del calo '+fmt(v)+' punti.'}
  a.forEach(([u,v],i)=>{let x=320+247*u/rx,y=172-140*v/ry;
   const o=i===90?add('path',{d:'M'+x+' '+(y-7)+'l7 7 -7 7 -7 -7Z',fill:'#112f46',stroke:'white'}):add('circle',{cx:x,cy:y,r:4.7,fill:u>0&&v>0?'#007b61':u<0&&v<0?'#c95423':'#557ab5',opacity:.68});
   o.onclick=o.onmouseenter=()=>describe(i)
  });describe(90)
 }
 for(const i of ['account','pair','scenario'])el(i).onchange=draw;draw()
 </script></html>"""
 Path('Perseo_ET205.html').write_text(h)
if __name__=='__main__':run()
