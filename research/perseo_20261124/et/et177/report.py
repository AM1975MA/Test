"""Rapporto offline. Eseguire dalla radice della replica dopo replica.py."""
from infer import read,M,D
import numpy as np,pandas as pd
P=read('gains');I=read('intervals');R=read('robust');O=read('omissions')
names={'UNICA':'UNICA','B':'B · 5 sedute','H':'H · Fino al rinnovo','S':'S · Un ETF','P':'P · Due ETF','J':'J · Combinata','D':'D · Rendimento','R':'R · Rischio relativo','F7':'F7 · Controllo'}
scs={'base':'Base','cost':'Costi doppi','lag':'Ritardo','joint':'Congiunto'}
def n(x,k=2,sign=False):
    return (format(float(x),('+' if sign and x!=0 else '')+'.'+str(k)+'f')).replace('.',',').replace('-','−')
def pct(x):return n(x*100)+'%'
def diff(x,k=2):
    return '<span class="'+('up' if x>0 else 'dn' if x<0 else '')+'">'+n(x,k,True)+'</span>'
def table(cols,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(s)+'</td>' for s in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def select(name,choices,contents):
    switches=''.join(f'<input type="radio" name="{name}" id="{name}{i}" '+('checked' if i==0 else '')+f'><label for="{name}{i}">{v}</label>' for i,v in enumerate(choices))
    styles=''.join(f'#{name}{i}:checked ~ .{name}{i}{{display:block}}' for i in range(len(choices)))
    return '<div class="pick"><style>'+styles+'</style>'+switches+''.join(f'<div class="pane {name}{i}">{s}</div>' for i,s in enumerate(contents))+'</div>'
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#142e47;font:16px/1.53 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-variant-numeric:tabular-nums}main{max-width:920px;margin:auto;background:white;padding:35px 52px 44px}header{border-top:5px solid #11766d;padding:18px 0 4px}small,.tag{font-weight:700;letter-spacing:.11em;font-size:12px;color:#07695e;text-transform:uppercase}h1{font-size:clamp(31px,5vw,47px);line-height:1.04;letter-spacing:-.043em;margin:19px 0}h2{font-size:24px;line-height:1.18;letter-spacing:-.025em;margin:8px 0 13px}h3{font-size:18px;margin:17px 0 6px}p{margin:9px 0 15px}.lead{font-size:19px;color:#2d4859}.note,footer{font-size:14px;color:#536879}.box{padding:14px 18px;background:#edf6f3;border-left:4px solid #107368;margin:17px 0}.box b,.up{color:#006f5b}.up,.dn{font-weight:650}.dn{color:#a73524}section{border-top:1px solid #dae1e2;padding:25px 0 18px}nav{display:flex;flex-wrap:wrap;gap:14px;margin:14px 0 18px}a{color:#04665d;text-underline-offset:3px}nav a{font-size:14px}.scroll{overflow-x:auto;margin:15px 0}table{border-collapse:collapse;font-size:15px;width:100%;white-space:nowrap}th,td{text-align:right;padding:10px 8px;border-bottom:1px solid #e6eaed}th{background:#edf1f3;color:#344f60;font-size:13px}td:first-child,th:first-child{text-align:left;font-weight:bold}tbody tr:hover{background:#f4f8f6}.pane{display:none}.pick{margin-top:14px}.pick input{position:absolute;opacity:0;width:1px;height:1px}.pick label{display:inline-block;background:#eaf0f1;padding:7px 14px;margin:0 6px 6px 0;border-radius:20px;cursor:pointer;font-size:14px;font-weight:650}.pick input:checked+label{background:#173651;color:white}.pick input:focus-visible+label{outline:2px solid #138c7a;outline-offset:2px}.key{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;font-size:14px}svg{width:100%;max-height:325px;display:block;margin:10px auto 0}svg text{font:12px Arial;fill:#536879}circle:hover{fill-opacity:1;r:5}summary{cursor:pointer;color:#04665d;font-weight:650;padding:9px 0}details{margin-top:8px}footer{border-top:2px solid #dfe7ea;padding-top:12px}ul{padding-left:22px}li{margin:7px 0}@media(max-width:650px){main{padding:18px 15px}h2{font-size:22px}header .tag{font-size:11px}.lead{font-size:17px}table{font-size:13px}td,th{padding:9px 6px}th{font-size:12px}.pick label{font-size:13px;padding:7px 10px}.note,.key{font-size:13px}.key{gap:9px}nav{gap:10px}.scroll{border-right:1px solid #e7ecec}td:first-child,th:first-child{position:sticky;left:0;background:#f4f7f8}}@media(max-width:520px){#conto .pane table{font-size:clamp(10px,3.2vw,14px)}#conto .pane th,#conto .pane td{padding:9px 3px}#conto .pane th{font-size:11px}}@media print{body{background:white}main{padding:0}nav,.pick input,.pick label{display:none}.pane{break-inside:avoid}section{break-inside:auto}h2{break-after:avoid}.scroll,details{break-inside:avoid}body,table{font-size:12px}}"""

style+=""".call{border:1px solid #dfe6e9;border-radius:12px;padding:17px 19px;margin:15px 0}.call b{font-size:18px}.stack{display:flex;width:100%;height:34px;margin-bottom:12px;overflow:hidden;border-radius:5px}.stack span{display:grid;place-items:center;color:white;font-size:14px;font-weight:bold}.row{display:flex;justify-content:space-between;font-size:14px;align-items:baseline;margin:8px 0 5px}.row small{font-weight:500;letter-spacing:0;text-transform:none;color:#526377}h2{max-width:760px}.code{color:#536879;font-size:13px;font-weight:600}.data{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.data div{background:#edf1f3;padding:10px 13px;border-radius:7px}.data b{display:block;font-size:24px}.data span{font-size:14px;color:#405967}footer{margin-top:5px}@media (max-width:520px){.data b{font-size:21px}.data div{padding:9px}.data span{font-size:12px}.call{padding:12px}.stack span{font-size:12px}}"""

style+=""".hero{background:#12324a;color:white;padding:22px;border-radius:12px}.hero p{margin:5px 0}.hero .tag{color:#8edfcf}.hero b{color:#cefff6}.hero .lead{color:#eef8fc}h1{font-size:clamp(30px,5vw,43px)}.row span{color:#526879}.scroll th{vertical-align:bottom}td:first-child{text-align:left}.scroll td:first-child{max-width:180px}.note strong{color:#253d57}@media print{.pane{display:block!important}.scroll{overflow:visible}.pick h3{margin-top:22px}details:not([open]){display:none}}"""
def chart(m):
    p=read('monthly');p=p[(p.market==m)&(p.scenario=='base')].pivot(index='month',columns='arm',values='log').reset_index()
    z={k:100*np.exp(np.r_[0,np.cumsum(p[k].to_numpy())]) for k in ('UNICA','H','D','J')}
    hi=np.ceil(max(max(v) for v in z.values())/20)*20
    lo=np.floor(min(min(v) for v in z.values())/20)*20
    colors=['#142e47','#b84130','#af6204','#058679']
    x=lambda j:42+j*465/34
    y=lambda v:196-173*(v-lo)/(hi-lo)
    svg=f'<svg viewBox="0 0 535 228" role="img" aria-label="Patrimonio mensile su base 100, {m}">'
    for v in np.linspace(lo,hi,5):
        h=y(v)
        svg+=f'<path d="M42 {h} H510" stroke="#dee6e7"/><text x="34" y="{h+4}" text-anchor="end">{n(v,0)}</text>'
    for i,c in zip([0,12,24,34],['gen 24','gen 25','gen 26','nov 26']):
        svg+=f'<text x="{x(i)}" y="218" text-anchor="middle">{c}</text>'
    for (k,v),c in zip(z.items(),colors):
        pattern='stroke-dasharray="4 3"' if k=='J' else ''
        svg+='<polyline stroke-linejoin="round" fill="none" stroke="'+c+'" stroke-width="2.7" '+pattern+' points="'+' '.join(f'{x(j):.2f},{y(a):.2f}' for j,a in enumerate(v))+'"/>'
        for j,a in enumerate(v):
            stamp='02/01/2024' if j==0 else 'Dopo '+p.month.iloc[j-1]
            svg+=f'<circle cx="{x(j)}" cy="{y(a)}" r="3" fill="{c}" fill-opacity="0.05"><title>{stamp} · {k} · {n(a)}</title></circle>'
    svg+='</svg><div class="key">'+''.join(f'<span style="color:{c}">● {k} <b>{n(v[-1],1)}</b></span>' for (k,v),c in zip(z.items(),colors))+'</div>'
    return svg

def panel(sc,field):
    p=P[P.sc==sc].set_index(['m','arm'])
    val=lambda k,m:p.loc[(m,k),field]
    def fmt(x):return diff(100*x) if field in ('gain','dd_change') else pct(x) if field!='orders' else int(x)
    return table(['Regola']+M,[[s]+[fmt(val(k,m)) for m in M] for k,s in names.items()])

style+=""".meter{height:13px;border-radius:4px;background:#dfe8ec;overflow:hidden}.meter div{background:#087567;height:100%}.meter.hot div{background:#ae4b31}.ratio{padding:9px 0}.ratio b{font-size:17px}.ratio .row{margin-bottom:7px}.ratio .row strong{font-size:20px}tbody tr:has(.focus){background:#e5f4ed}.smalltext{font-size:13px}.em{font-weight:bold;color:#0c695c}.data div b{color:#153653}@media (max-width:520px){header .hero{padding:15px}.hero p.lead{font-size:16px}.ratio .row{gap:7px}.ratio .row strong{white-space:nowrap}h1{font-size:32px}.key{gap:8px}.scroll{border-right:none}td:first-child, th:first-child{max-width:157px}}"""
def crisis():
    f=read('byclass').groupby('group').sum(numeric_only=True)
    s='<div class="call"><small>Quando ha aiutato il taglio isolato?</small>'
    for g,l in [('both','Perdita persistente di entrambi'),('single','Perdita persistente di uno'),('none','Nessuna perdita persistente')]:
        u=f.loc[g];pctg=100*u.help/u.n
        s+=f'<div class="ratio"><div class="row"><b>{l}</b><strong>{int(u.help)} su {int(u.n)}</strong></div><div class="meter"><div style="width:{pctg:.2f}%"></div></div></div>'
    return s+'</div>'
def recovery():
    t=read('recoveries').query("sample=='actual'")
    return table(['Area','Allarmi','Utile breve','Utile a fine','Recuperi svaniti','Taglio utile¹'],[[r.m,int(r.n),int(r.short_positive),int(r.end_positive),int(r.lost),int(r.help)] for r in t.itertuples()])
def count():
    t=read('scores').query("group=='alert'")
    return table(['Area','Validi','Nessuno','Uno','Entrambi'],[[r.m,int(r.n),int(r.none),int(r.one),int(r.both)] for r in t.itertuples()]+[['Totale',int(t.n.sum()),int(t.none.sum()),int(t.one.sum()),int(t.both.sum())]])
def focus():
    t=read('focus')
    return table(['Area','Apertura','ETF ridotto','Stima','Esito','Impatto¹'],[[r.m,r.date,r.ticker,pct(r.predicted),pct(r.real),diff(r.impact*100)] for r in t.itertuples()])
def diag():
    t=read('split').query("group=='all'")
    return table(['Area','Errore totale','Parte comune','Differenza'],[[r.m,diff(100*r.total_pct)+'%',diff(100*r.common_pct)+'%',diff(100*r.diff_pct)+'%'] for r in t.itertuples()])
def accuracy():
    t=read('scores').query("group=='all'")
    return table(['Area','Origini','Modello','Volatilità¹','Frequenze'],[[r.m,int(r.n),n(r.p_brier,4),n(r.s_brier,4),n(r.f_brier,4)] for r in t.itertuples()])
def sell():
    t=read('sell').query("group=='first'")
    return table(['Area','ETF ridotti','Atteso','Osservato','Oltre costo'],[[r.m,int(r.n),pct(r.pred),pct(r.real),int(r.over_cost)] for r in t.itertuples()])
def omit(m):
    rows=[]
    for r in R.query('m==@m').itertuples():
        b=I[(I.family=='account')&(I.block==6)&(I.m==m)&(I.ref==r.arm)]
        if r.arm=='R':b=I[(I.family=='relative')&(I.block==6)&(I.m==m)&(I.ref=='R-UNICA')]
        b=b.iloc[0]
        if r.omit_n==0:rows.append([r.arm,0,'—','—','—','—']);continue
        interval=(n(b.lo*100,2,True)+' a '+n(b.hi*100,2,True)) if pd.notna(b.lo) else '—'
        rows.append([r.arm,int(r.omit_n),diff(100*r.omit_min),diff(100*r.omit_max),diff(100*r.without_best3),interval])
    return '<h3>'+m+'</h3>'+table(['Regola','Azioni','Δ min','Δ max','Senza 3¹','Intervallo 95%²'],rows)
def years():
    y=read('years')
    return table(['Area','Periodo','UNICA','H','J','D','R'],[[m,lab]+[pct(y[(y.m==m)&(y.arm==k)&(y.part==s)][col].iat[0]) for k in ('UNICA','H','J','D','R')] for m in M for lab,s,col in [('2024','2024','ret'),('2025','2025','ret'),('2026¹','2026','ret'),('24 mesi²','24m','cagr')]])
def detail(m):
    z=read('isolated');a=z[z.m==m];rows=[]
    for t in a.itertuples():
        label=['Nessuno','Uno','Uno','Entrambi'][int(t.y)] if t.scored else 'Incompleto'
        rows.append([t.date,t.finish if t.mature else 'Fine serie',label,pct(t.control5),pct(t.control_end),diff(100*t.gain_terminal)])
    return '<details><summary>'+m+' · '+str(len(rows))+' allarmi</summary>'+table(['Segnale','Rinnovo','Persistenza','Breve','Fine','Vantaggio¹'],rows)+'</details>'

case=read("focus").query("m=='TR' & date=='2024-11-04'").iloc[0]
html=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET177 · Quanto dura il calo?</title><style>{style}</style></head>
<body><main><header><div class="tag">Perseo ETF &nbsp; / &nbsp; ET177 A–G &nbsp; / &nbsp; 20 dicembre 2026</div>
<h1>Quando conviene ridurre l’esposizione ai due ETF?</h1>
<div class="hero"><div class="tag">Decisione di ricerca</div><p class="lead"><b>Conservare UNICA.</b> Quando la perdita persiste su entrambi i fondi, dimezzare l’esposizione aiuta in 11 casi su 12. Il modello non ha individuato in anticipo nessuno dei 12 casi come perdita congiunta.</p></div>
<p class="note">Dal 2 gennaio 2024 al 2 novembre 2026 · 34 mesi di sviluppo · USA, Europa e Trade Republic (TR) separati. Risultati storici simulati dopo i costi e prima delle imposte.</p>
<nav><a href="#conto">CAGR</a><a href="#durata">Recuperi</a><a href="#filtro">Interventi</a><a href="#stima">Previsione</a><a href="#stress">Robustezza</a><a href="#registro">98 allarmi</a></nav></header>
<section id="conto"><small>01 · Il conto</small><h2>Il filtro interviene cinque volte</h2>
<p>La regola combinata J dimezza soltanto la quota dei fondi che superano sia la soglia di probabilità sia quella di costo. Il primo segnale del piano rimane attivo fino al rinnovo. In USA aggiunge 0,09 punti di CAGR con una sola seduta di intervento. In Europa rimane inattiva. In TR sottrae 3,28 punti.</p>
{select('metric',['CAGR','Δ CAGR','Calo massimo','Esposizione','Ordini'],['<h3>'+label+'</h3>'+panel('base',k) for k,label in [('cagr','Rendimento annuo composto'),('gain','Differenza da UNICA in punti di CAGR'),('maxdd','Perdita massima rispetto al picco alle aperture'),('exposure','Quota media investita alle aperture'),('orders','Eseguiti simulati')]])}
<p class="note">UNICA mantiene i pesi di partenza e le difese storiche. F7 è il confronto a pesi pari. Differenze calcolate prima dell’arrotondamento.</p>
<details open><summary>Come leggere le varianti</summary>
<ul><li><b>B e H.</b> Quando entrambi peggiorano, B dimezza la quota complessiva per un massimo di cinque sedute come in ET176. H estende il primo taglio al rinnovo.</li>
<li><b>S, P e J.</b> S agisce sul singolo ETF segnalato. P agisce se entrambi sono segnalati. J segue il primo segnale ammissibile di uno o due ETF per piano. In questo storico J coincide con S perché l’unico avviso di P arriva dopo un intervento già attivo.</li>
<li><b>D e R.</b> D richiede debolezza e perdita attesa superiore ai costi. R richiede inoltre una probabilità di persistenza sopra la frequenza storica locale. R è un controllo descrittivo aggiunto dopo aver contato i segnali di J, prima di misurare gli esiti.</li></ul></details>
<div class="box"><b>Il costo della protezione su TR.</b> Con H il calo massimo migliora da −26,31% a −16,66%, mentre il CAGR diminuisce da 65,43% a 49,18%. Anche in USA il rischio scende, insieme al rendimento.</div>
<h3>Capitale a partire da 100</h3>
{select('path',M,['<h3>'+m+'</h3>'+chart(m) for m in M])}
<p class="note">Valutazione alla prima apertura del mese. La linea tratteggiata indica J e in EU coincide con UNICA. I valori in legenda sono i capitali finali. Il calo massimo usa tutte le aperture.</p></section>
<section id="durata"><small>02 · I 98 allarmi di ET176</small><h2>Quanti recuperi durano fino al rinnovo?</h2>
<div class="data"><div><b>64</b><span>guadagni iniziali</span></div><div><b>52</b><span>ancora positivi al rinnovo</span></div><div><b>12</b><span>guadagni svaniti</span></div></div>
<p>Per 96 allarmi è osservabile un rinnovo effettivo. UNICA guadagna in 64 casi nel primo intervallo e in 62 sull’intero tratto. Dodici rialzi si esauriscono e dieci perdite lasciano posto a un guadagno. Nell’ultima coppia TR due allarmi arrivano a fine serie prima del rinnovo.</p>
{recovery()}
<p class="note">Il periodo breve va dall’apertura eseguibile alla quinta apertura successiva o al rinnovo se precedente. ¹ Abbiamo ricalcolato il conto con il solo taglio di quell’allarme. In 33 casi il capitale è maggiore all’apertura del rinnovo, in 34 alla fine del conto. Il caso TR del 26 maggio 2025 cambia segno dopo l’apertura. Su 69 primi allarmi con rinnovo osservato il taglio aiuta in 22 casi a fine conto.</p>
<h3>Il comportamento dei due fondi</h3>
<p>Abbiamo definito persistente la perdita di un ETF quando almeno metà delle aperture valide successive rimane sotto il prezzo di decisione e il rendimento al rinnovo è peggiore del costo stimato di uscita e rientro. Per 95 allarmi ci sono gli estremi e una copertura sufficiente di entrambi gli ETF.</p>
{count()}{crisis()}
<p class="note">Le tre classi sono note solo a posteriori. In 47 delle 58 finestre senza perdita persistente entrambi i fondi terminano in positivo. Il taglio isolato viene valutato sul patrimonio terminale e include le successive operazioni. I 12 casi con doppia persistenza provengono da nove piani. Più finestre possono riferirsi alla stessa perdita.</p>
</section>
<section id="filtro"><small>03 · Cinque interventi di J</small><h2>Una singola scelta cambia il segno del risultato TR</h2>
<p>A ogni nuovo piano e ogni cinque sedute un fondo è debole se il ritmo giornaliero delle ultime cinque sedute è negativo e inferiore al ritmo delle quindici precedenti. Per dimezzarne il peso J richiede anche una probabilità individuale di persistenza oltre il 50% e un rendimento previsto peggiore del costo di andata e ritorno. Il peso liberato resta in liquidità.</p>
{focus()}
<p class="note">Stima e rendimento osservato sono quelli del fondo ridotto fino al rinnovo. ¹ Differenza in punti di CAGR tra J e la simulazione che omette quel singolo intervento. Le differenze non si sommano.</p>
<div class="box"><b>4 novembre 2024.</b> La stima del secondo ETF in TR era {pct(case.predicted)}. Il fondo guadagna invece il {pct(case.real)} fino al 3 dicembre. Ridurne il peso costa 3,98 punti di CAGR nel periodo. Omettendo questa decisione, lo scarto di J da UNICA passa da −3,28 a +0,70 punti. L’episodio resta nel risultato ufficiale.</div>
<p>L’unica proposta di riduzione di entrambi gli ETF arriva su TR il 17 aprile 2024. Quel piano aveva già attivato J il 10 aprile. Provata separatamente, P perde 0,15 punti di CAGR in TR.</p></section>
<section id="stima"><small>04 · Qualità predittiva</small><h2>Una stima media più precisa può sbagliare proprio le vendite</h2>
<p>Il modello assegna probabilità a quattro esiti. La persistenza può riguardare nessuno, il primo ETF, il secondo o entrambi. Nel confronto con le frequenze storiche, l’errore di Brier aumenta in tutte le aree.</p>{accuracy()}
<p class="note">Errore più basso significa previsioni migliori. ¹ Il controllo ridotto usa età del piano, volatilità e correlazione. I calcoli usano 454 osservazioni misurabili sulle 479 previste. Mancano dati iniziali in 14 casi, il rinnovo in 10 e dati di esito sufficienti in uno.</p>
<h3>Quale parte della previsione dei rendimenti migliora?</h3>
{diag()}
<p class="note">Riduzione percentuale dell’errore quadratico medio rispetto alla media storica, in verde quando migliora. La parte comune è la semisomma dei rendimenti, la differenza è il semiscarto. Le percentuali usano denominatori differenti. L’analisi è successiva al risultato principale.</p>
<p>Negli USA il progresso è nello scarto fra i fondi. In EU e TR è nella parte comune. Il segno di questi risultati si conserva anche usando solo la prima origine del piano. Le bande simultanee comprendono zero.</p>
<h3>Che cosa succede con la sola soglia di costo?</h3>
{sell()}
<p class="note">D interviene su 37 quote di ETF in 35 decisioni. Per 11 quote la perdita osservata supera il costo previsto. I rendimenti sono medi per quota proposta fino al rinnovo. Il confronto non include le successive difese del conto. Anche il controllo R, con 33 decisioni, perde CAGR nelle tre aree.</p></section>
<section id="stress"><small>05 · Robustezza</small><h2>Confronto con UNICA a parità di attriti</h2>
{select('cost',list(scs.values()),['<h3>'+label+' · Δ CAGR su UNICA in punti</h3>'+panel(k,'gain') for k,label in scs.items()])}
<p class="note">Base a 15 punti base per lato più 1 per ordine. Lo scenario costi doppi porta la componente proporzionale a 30 punti base. Ritardo di una seduta in apertura. Lo stress congiunto applica entrambi e aggiunge 10 punti base agli stop. Gli ordini effettivi simulati determinano le spese. La soglia nominale serve solo a decidere.</p>
<h3>Durata e concentrazione</h3>
{select('leave',M,[omit(m) for m in M])}
<p class="note">Minimo e massimo Δ CAGR in punti senza una singola azione. ¹ Vantaggio relativo composto annualizzato togliendo i tre mesi più favorevoli. ² Intervallo simultaneo del vantaggio logaritmico annuo in punti. I trattini indicano assenza di interventi o variabilità insufficiente. Gli scarti prossimi a zero sono arrotondati.</p>
<details><summary>Rendimenti per anno e CAGR dei primi 24 mesi</summary>{years()}<p class="note">Rendimenti da apertura ad apertura. ¹ Gennaio–ottobre 2026 fino al 2 novembre. ² CAGR dal 2 gennaio 2024 al 2 gennaio 2026.</p></details>
<details><summary>Modelli, costi e controlli metodologici</summary>
<p>Dal 2020 la formazione usa piani chiusi prima del trimestre di previsione. I due ETF sono scambiati simmetricamente a metà peso e ogni mese pesa allo stesso modo. Il classificatore logistico e la regressione ridge usano le sole barre disponibili, trend a 5 e 20 sedute, accelerazione, volatilità, distanza dal massimo, frequenza dei ribassi, correlazione, debolezza ed età del piano. La data futura del rinnovo non è una variabile esplicativa. Le scelte di un piano decadono quando subentra il successivo.</p>
<p>Il costo nominale è lo 0,30% più due ticket da 1 divisi per metà della quota di patrimonio del singolo fondo prevista dal piano. L’ammontare usa il patrimonio UNICA già conosciuto. Per le misure locali servono due estremi con prezzo e volume positivi e almeno l’80% delle aperture successive valide. Si usano le regole del simulatore per la contabilità giornaliera.</p>
<p>12.000 ricampionamenti circolari sincronizzati, seme 20261212, blocchi principali di sei mesi e controlli a tre e dodici. Correzione del massimo standardizzato per ciascuna famiglia. I mesi comuni sono 33 per le previsioni, 29 sulle sole prime origini e 34 per i conti. Si richiedeva fra l’altro un incremento di almeno 0,50 punti di CAGR in ogni area. Nessuna regola raggiunge la soglia.</p></details>
</section><section id="registro"><small>06 · Dettaglio delle diramazioni</small><h2>Un taglio alla volta</h2>
<p>Ogni simulazione parte da UNICA e dimezza l’esposizione dall’allarme fino al cambio di piano o alla fine della serie. Breve e fine riportano il rendimento di UNICA sui due orizzonti.</p>
{''.join(detail(m) for m in M)}
<p class="note">¹ Vantaggio percentuale di patrimonio a fine conto rispetto a UNICA, comprensivo degli effetti successivi al rinnovo. I due casi senza rinnovo sono troncati e inclusi solo nel dettaglio delle 98 simulazioni. Un ulteriore caso dispone del conto ma manca di prezzi validi per classificare la coppia.</p>
</section><footer><p><strong>Verifica.</strong> 108 conti, 23.946 eseguiti simulati, 149 omissioni, 98 tagli isolati e 36 controlli riconciliati con ET176. Nessun ordine reale. Gli input storici ereditano i limiti sulla disponibilità originaria, sulle rettifiche e sulle distribuzioni. Risultati di sviluppo su una storia già esplorata.</p>
<a href="https://github.com/AM1975MA/Test/blob/321ce52e340bee5feccc9c5d32bfa4f37aeaff1f/docs/perseo/esperimenti/2026-12-20_ET177ABCDE_v1.md">Piano A–E</a> · <a href="https://github.com/AM1975MA/Test/commit/323eebc841b1906d343434937f2c9856eee9c2ea">Stime</a> · <a href="https://github.com/AM1975MA/Test/commit/5ef7dd42bf779ea5c4235929bb162e4f46873cf4">Piano F</a> · <a href="https://github.com/AM1975MA/Test/commit/2eab14cbc1b12d2d481f95479cc8ac67fdee8454">Diagnosi G</a> · <a href="https://github.com/AM1975MA/Test/tree/5959e02b387dc4af407e34ea66bc64a9135349d8/research/perseo_20261124/et/et177">Codice e risultati</a></footer></main></body></html>"""
(D/'Perseo_ET177.html').write_text(html,encoding='utf-8')
