"""Rapporto offline. Eseguire dalla radice della replica dopo check.py."""
from infer import read,M,D
import numpy as np,pandas as pd
P=read('gains');I=read('intervals');R=read('robust');O=read('omissions')
A=read('diagnosis_A').set_index('m');B=read('diagnosis_B').set_index(['m','segment'])
V=read('activity').set_index(['m','arm'])
names={'UNICA':'UNICA','A':'A · Pesi','B':'B · Taglio','AB':'A + B','F7':'F7 · Controllo'}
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
    z={k:100*np.exp(np.r_[0,np.cumsum(p[k].to_numpy())]) for k in ('UNICA','A','B','AB')}
    hi=np.ceil(max(max(v) for v in z.values())/20)*20
    lo=np.floor(min(min(v) for v in z.values())/20)*20
    colors=['#142e47','#05756b','#b26c04','#b03c35']
    x=lambda j:42+j*465/34
    y=lambda v:196-173*(v-lo)/(hi-lo)
    svg=f'<svg viewBox="0 0 535 228" role="img" aria-label="Patrimonio mensile su base 100, {m}">'
    for v in np.linspace(lo,hi,5):
        h=y(v)
        svg+=f'<path d="M42 {h} H510" stroke="#dee6e7"/><text x="34" y="{h+4}" text-anchor="end">{n(v,0)}</text>'
    for i,c in zip([0,12,24,34],['gen 24','gen 25','gen 26','nov 26']):
        svg+=f'<text x="{x(i)}" y="218" text-anchor="middle">{c}</text>'
    for (k,v),c in zip(z.items(),colors):
        svg+='<polyline stroke-linejoin="round" fill="none" stroke="'+c+'" stroke-width="2.7" points="'+' '.join(f'{x(j):.2f},{y(a):.2f}' for j,a in enumerate(v))+'"/>'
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
def summary():
    return select('metric',['CAGR','Δ CAGR','Calo massimo','Esposizione','Ordini'],['<h3>'+label+'</h3>'+panel('base',k) for k,label in [('cagr','Rendimento annuo composto'),('gain','Differenza da UNICA in punti di CAGR'),('maxdd','Perdita massima rispetto al picco alle aperture'),('exposure','Quota media investita alle aperture'),('orders','Numero di eseguiti simulati')]])
def diagA():
    rows=[];rows2=[]
    for m in M:
        a=A.loc[m]
        rows.append([m,int(a.forecast),int(a.n_actions),int(V.loc[(m,'A'),'A_dates']),f'{int(a.cover_real)} / {int(a.mature)}',n(a.predicted_real*1e4,1,True),diff(a.net_real*1e4,1)])
        rows2.append([m,int(a.valid),n(100*a.rmse,3),n(100*a.zero,3),n(100*a.m2,3)])
    return table(['Area','Stime','Segnali','Pesi variati','Sopra costo','Attesi¹','Osservati¹'],rows)+"""<p class="note">¹ Punti base di patrimonio per intervento valutabile. Misura teorica su una quota del 10%, al netto del costo previsto. Dati mancanti, stop, riserve e ordini compensati spiegano perché la stima locale e il conto possono divergere.</p>"""+table(['Area','Coppie','Errore A','Scarto zero','Modello ET174'],rows2)
def diagB():
    s='<div class="call"><b>Come è andata UNICA durante gli allarmi</b>'
    for m in M:
        b=B.loc[(m,'cut')]
        s+=f'<div class="row"><b>{m}</b><span>{int(b.n)} finestre · {int(b.days)} sedute</span></div>'
        s+='<div class="stack">'+''.join(f'<span style="width:{v/b.n*100}%;background:{col}">{int(v)} {key}</span>' for v,col,key in [(b.positive,'#067168','positive'),(b.negative,'#aa412f','negative')])+'</div>'
    return s+'</div>'
def compareB():
    rows=[]
    for m in M:
        t=B.loc[(m,'cut')];z=B.loc[(m,'normal')];a=B.loc[(m,'all')]
        rows.append([m,f'{int(t.down)} / {int(t.valid)}',pct(t.avg),pct(z.avg),int(t.overlap),int(a.n-z.n-t.n)])
    return table(['Area','Calo di entrambi','Con allarme','Senza allarme','Anche A¹','Dati assenti'],rows)
def interact():
    a=read('interaction').query("sc=='base'")
    return table(['Area','AB − A','AB − B','Interazione','Sedute insieme'],[[t.m,diff(100*t.over_A),diff(100*t.over_B),diff(100*t.interaction),int(V.loc[(t.m,'AB'),'both'])] for t in a.itertuples()])
def years():
    y=read('years')
    return table(['Area','Periodo','UNICA','A','B','AB'],[[m,lab]+[pct(y[(y.m==m)&(y.arm==k)&(y.part==s)][col].iat[0]) for k in ('UNICA','A','B','AB')] for m in M for lab,s,col in [('2024','2024','ret'),('2025','2025','ret'),('2026¹','2026','ret'),('24 mesi²','24m','cagr')]])
def fragility(m):
    rows=[]
    for r in R.query('m==@m').itertuples():
        b=I[(I.family=='account')&(I.block==6)&(I.m==m)&(I.ref==r.arm)].iloc[0]
        rows.append([r.arm,int(r.active_n),diff(100*r.omit_min),diff(100*r.omit_max),diff(100*r.without_best3),
              n(b.lo*100,2,True)+' a '+n(b.hi*100,2,True)])
    return '<h3>'+m+'</h3>'+table(['Regola','Omissioni','Δ min','Δ max','Senza 3¹','Intervallo 95%²'],rows)
def detail(m):
    s=''
    for k in ['A','B']:
        z=O[(O.m==m)&(O.arm==k)].sort_values('date')
        if k=='A':
            p=read('pairs').query('m==@m').set_index('date')
            def line(t):
                x=p.loc[t.date]
                return [t.date,(x.fav if x.A==-1 else x.mate) if x.played else 'Inattivo',n(x.pred*x.A*100),n(x.hurdle*100),
                     n(x.actual*x.A*100,2,True) if x.observed else 'n.d.',diff(100*t.impact)]
            s+='<details><summary>'+m+' · '+str(len(z))+' scelte sui pesi</summary><p class="note">Differenze in punti percentuali a favore del fondo rinforzato. Ultima colonna in punti di CAGR.</p>'+table(['Piano','Rinforzato','Stima','Soglia','Esito','Impatto'],[line(t) for t in z.itertuples()])+'</details>'
        else:
            p=read('weekly').query('m==@m').set_index('date')
            s+='<details><summary>'+m+' · '+str(len(z))+' allarmi congiunti</summary>'+table(['Inizio','Sedute','UNICA','B','Impatto'],[[t.date,int(p.loc[t.date,'days']),pct(p.loc[t.date,'unica']),pct(p.loc[t.date,'cut']),diff(t.impact*100)] for t in z.itertuples()])+'</details>'
    return s

html=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET176 · Pesi dei due ETF ed esposizione</title><style>{style}</style></head>
<body><main><header><div class="tag">Perseo ETF &nbsp; / &nbsp; ET176 A–E &nbsp; / &nbsp; 20 dicembre 2026</div>
<h1>Come cambiano i rendimenti quando si spostano i pesi o si riduce l’esposizione?</h1>
<div class="hero"><div class="tag">Esito della simulazione</div><p class="lead"><b>Conservare UNICA.</b> La combinazione perde 10,73 punti di CAGR negli USA, 6,62 in Europa e 7,52 su Trade Republic. Solo la modifica dei pesi in Europa dà un piccolo guadagno, che scompare con una seduta di ritardo.</p></div>
<p class="note">Dal 2 gennaio 2024 al 2 novembre 2026 · 34 mesi di sviluppo · risultati storici simulati dopo i costi e prima delle imposte. I tre panieri sono valutati separatamente.</p>
<nav><a href="#conto">Confronto</a><a href="#a">Pesi</a><a href="#b">Esposizione</a><a href="#ab">Combinazione</a><a href="#stress">Verifiche</a><a href="#traccia">Dettaglio</a></nav></header>
<section id="conto"><small>01 · Stessi fondi e stesse difese</small><h2>Il risultato delle due modifiche</h2>
<p>A ridistribuisce il capitale fra i due ETF. B sposta temporaneamente una parte in liquidità. AB applica entrambe le regole agli stessi segnali. F7 è il confronto storico a pesi pari. UNICA è la strategia di riferimento con pesi differenziati e protezioni già attive.</p>
{summary()}
<p class="note">Le variazioni partono dai dati a piena precisione. Le cifre arrotondate possono differire di un centesimo. Per i risultati del periodo 2022–26 il riferimento è diverso.</p>
<h3>Andamento del capitale a partire da 100</h3>
{select('path',M,['<h3>'+m+'</h3>'+chart(m) for m in M])}
<p class="note">Capitale alla prima apertura di ciascun mese e alla valutazione finale. I valori in legenda sono quelli di fine simulazione. Il calo massimo è misurato su tutte le aperture.</p></section>
<section id="a"><small>02 · A / Vantaggio relativo netto</small><h2>Il vincitore previsto copre il costo in 19 casi su 46</h2>
<p>La stima confronta il rendimento del compagno con quello del favorito. Se la differenza in valore assoluto supera la stima degli attriti di andata e ritorno, si spostano dieci punti della quota attiva verso l’ETF previsto migliore. Il peso del favorito può così variare da circa il 57% all’85%.</p>
{diagA()}
<p class="note">Errore quadratico medio in radice, in punti di rendimento. Un valore più basso indica una previsione più precisa. A ha l’errore maggiore in tutti i panieri. ET174 M2 sottrae due stime ottenute separatamente.</p>
<p>Le previsioni disponibili sono 94 su 102. Le difese esistenti bloccano tre delle 51 proposte. Fra le 48 variazioni effettive ne restano 46 con esito mensile misurabile. La direzione è corretta in 20 e il costo stimato è coperto in 19. Il risultato economico include anche ottobre 2026 in USA e TR, per cui manca l’apertura mensile P01 seguente.</p>
<div class="box"><b>Il caso europeo.</b> Il 1° aprile 2025 il modello incrementa IBCJ.DE dal 75% all’85% della coppia riducendo XS8R.DE. Se si omette solo quel trasferimento, il vantaggio complessivo scende da +0,26 a −0,20 punti di CAGR. Ritardando di una seduta tutte le esecuzioni scende a −0,06 punti.</div>
<details><summary>Come sono calcolate le stime</summary><p>Si parte dal 2022. Ogni trimestre una regressione ridge per paniere apprende lo scarto fra i rendimenti di fondi di famiglie diverse. Entrano soltanto mesi completati prima del trimestre. Ogni mese ha lo stesso peso. Si usano al massimo venti rappresentanti per posizione più i titolari, se disponibili. In TR a febbraio 2024 manca una coppia valida per la formazione.</p><p>Il modello usa trend a 5, 20 e 50 sedute, accelerazione, volatilità, probabilità e segno dei movimenti estremi, stima della loro ampiezza e correlazione della coppia. La soglia è lo 0,60% più quattro ticket da 1 divisi per il 10% del patrimonio di UNICA noto all’ultima apertura disponibile. La stima del costo serve solo alla decisione. Il simulatore calcola gli ordini e gli attriti effettivi. La previsione scade al piano nativo successivo, che in TR può precedere la fine del mese.</p></details></section>
<section id="b"><small>03 · B / Debolezza simultanea</small><h2>Il taglio lascia fuori parte dei recuperi</h2>
<p>Ogni cinque sedute e a ogni nuovo piano si controllano entrambi i fondi. Ciascuno deve avere un rendimento logaritmico medio a cinque sedute negativo e inferiore a quello delle quindici precedenti. Il conto dimezza l’esposizione residua per un massimo di cinque sedute. Un nuovo allarme può prolungare il taglio.</p>
{diagB()}
{compareB()}
<p class="note">Rendimento medio di UNICA per finestra con e senza allarme, sulle finestre osservabili. Le durate possono variare da una a cinque sedute. Il calo di entrambi gli ETF richiede due serie complete alle aperture. ¹ Almeno una seduta con la variazione di peso A attiva.</p>
<p>Le 98 finestre segnalate formano 80 episodi consecutivi. Nei 34 intervalli negativi per UNICA l’esposizione ridotta spesso aiuta. I guadagni lasciati sul tavolo nelle altre 64 finestre superano le perdite evitate in tutti i panieri. Ai costi base si aggiungono 56, 83 e 70 eseguiti rispettivamente.</p>
<div class="box"><b>Il compromesso più evidente è su TR.</b> Il calo massimo migliora da −26,31% a −22,23%. Il CAGR scende da 65,43% a 57,83%. In Europa peggiorano sia il rendimento sia il calo massimo.</div></section>
<section id="ab"><small>04 · AB / Effetto congiunto</small><h2>La riduzione dell’esposizione peggiora sempre il risultato di A</h2>
{interact()}
<p class="note">Punti di CAGR. AB − A misura l’effetto dell’aggiunta di B ai pesi modificati. AB − B misura l’effetto inverso. L’interazione è CAGR(AB) − CAGR(A) − CAGR(B) + CAGR(UNICA). Include anche la capitalizzazione composta e le differenze di esecuzione.</p>
<p>In USA le due modifiche perdono insieme meno della somma delle perdite separate. Il risultato rimane peggiore di entrambe le versioni singole. Aggiungere A a B recupera meno di un decimo di punto in EU e TR. I due segnali coincidono effettivamente in 40 finestre.</p></section>
<section id="stress"><small>05 · Robustezza</small><h2>La conclusione regge agli stress</h2>
{select('cost',list(scs.values()),['<h3>'+label+' · Δ CAGR su UNICA in punti</h3>'+panel(k,'gain') for k,label in scs.items()])}
<p class="note">Base a 15 punti base per lato più 1 per ordine. Lo scenario costi doppi porta a 30 punti base il costo proporzionale. Il ritardo sposta le esecuzioni di una seduta. Lo stress congiunto aggiunge anche 10 punti base sugli stop. Ogni colonna usa il proprio conto UNICA con gli stessi attriti.</p>
<h3>Quanto conta una singola scelta?</h3>
{select('leave',M,[fragility(m) for m in M])}
<p class="note">Minimo e massimo Δ CAGR in punti togliendo una decisione alla volta. I conteggi mostrano i segnali attivi. Dei 298 ricalcoli, sei verificano proposte inattive su A e AB. ¹ Vantaggio relativo composto annualizzato dopo aver escluso i tre mesi più favorevoli. ² Intervallo simultaneo del vantaggio logaritmico annuo in punti, distinto dalla differenza di CAGR.</p>
<p>Nessun limite inferiore è sopra zero. Il danno di B in Europa persiste con blocchi di 3, 6 e 12 mesi. Il campione resta breve e già esplorato. Queste prove non stabiliscono che ogni possibile modello di pesatura o difesa sia inefficace.</p>
<details><summary>Rendimenti per anno e CAGR sui primi 24 mesi</summary>{years()}<p class="note">Rendimenti da apertura ad apertura. ¹ Gennaio–ottobre 2026 fino al 2 novembre, senza annualizzare. ² CAGR dal 2 gennaio 2024 al 2 gennaio 2026. In tutti e tre i panieri i primi 24 mesi confermano il vantaggio di UNICA sulle tre modifiche.</p></details>
<details><summary>Criteri di decisione e incertezza</summary><p>La soglia iniziale era +0,50 punti di CAGR su UNICA in ogni paniere, senza regressione su F7 in base o su UNICA negli stress. Peggioramento del calo massimo ammesso entro un punto. Servivano inoltre resistenza alle omissioni e ai tre mesi migliori, almeno un limite inferiore positivo senza danno significativo e, per AB, vantaggio su entrambe le varianti isolate.</p><p>12.000 ricampionamenti circolari sincronizzati, seme 20261212. Blocchi principali di sei mesi con controllo a tre e dodici. Correzione sul massimo standardizzato per famiglia. 34 mesi comuni per i conti e 26 per gli errori previsivi. Le tre aree possono contenere esposizioni simili.</p></details></section>
<section id="traccia"><small>06 · Verifica degli episodi</small><h2>Quali scelte hanno inciso di più?</h2>
<p>L’impatto è il CAGR della variante meno il CAGR ricalcolato senza quella singola decisione, in punti. Gli effetti non si sommano. Le finestre B riportano anche il rendimento dei due conti durante l’intervallo.</p>
{''.join(detail(m) for m in M)}
</section><footer><p><strong>Controlli.</strong> 60 conti, 14.206 eseguiti simulati nel periodo, 24 controlli confrontati con Q ed ET175. Nessun ordine reale. Gli input storici ereditano i limiti sulla disponibilità originaria dei dati e sul trattamento delle distribuzioni. In base, le valutazioni con apertura mancante su posizioni detenute sono 0 USA, 1 EU e 2 TR per ciascun conto. Nessuna esecuzione con volume segnalato come non valido.</p>
<a href="https://github.com/AM1975MA/Test/blob/63ad1ffdf27dfdf8c0805baed30848f30406e452/docs/perseo/esperimenti/2026-12-20_ET176ABCDE_v1.md">Piano iniziale</a> · <a href="https://github.com/AM1975MA/Test/commit/7f489f60d784f302f9895ec25267f69d341032d5">Segnali congelati</a> · <a href="https://github.com/AM1975MA/Test/tree/a8fd5f5f78e21b278ab10e4543f7935400c2cd49/research/perseo_20261124/et/et176">Codice e risultati</a></footer></main></body></html>"""
(D/'Perseo_ET176.html').write_text(html,encoding='utf-8')
