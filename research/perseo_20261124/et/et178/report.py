"""Rapporto offline. Eseguire dalla radice della replica dopo replica.py."""
from infer import read,M,D
import numpy as np,pandas as pd
P=read('gains');I=read('intervals');R=read('robust');O=read('omissions')
from base178 import rd
Z=rd(D/'outcomes.csv.gz')
A=read('accounts')
V=Z[Z.valid & Z.V.ne(0)]
names={'UNICA':'UNICA','V':'V · Cinque scelte','N':'N · Senza uscita','S':'S · Un ETF','H':'H · Dimezza entrambi','X':'X · Solo uscita','C':'C · Doppia verifica','T':'T · Dai rendimenti','J':'J · ET177','F7':'F7 · Controllo'}
act=['Mantieni','½ primo','½ secondo','½ entrambi','Esci']
scs={'base':'Base','cost':'30 pb','lag':'Ritardo','joint':'Congiunto'}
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
    z={k:100*np.exp(np.r_[0,np.cumsum(p[k].to_numpy())]) for k in ('UNICA','V','N','C')}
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
        pattern='stroke-dasharray="4 3"' if k=='C' else ''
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
def result():
    z=P[P.sc=='base'].set_index(['m','arm'])
    return table(['Paniere','UNICA','V','Δ punti','Calo UNICA','Calo V'],
       [[m,pct(z.loc[(m,'UNICA'),'cagr']),pct(z.loc[(m,'V'),'cagr']),diff(100*z.loc[(m,'V'),'gain']),
         pct(z.loc[(m,'UNICA'),'maxdd']),pct(z.loc[(m,'V'),'maxdd'])] for m in M])
def choice():
    rows=[]
    for j in [1,2,3,4]:
        p=V[V.V==j];g=p.gain_V
        rows.append([act[j],(Z.V==j).sum(),len(g),(g>1.e-10).sum(),(g< -1.e-10).sum(),(abs(g)<=1.e-10).sum()]+
              ([diff(1.e4*p.forecast_V.mean(),1),diff(1.e4*g.mean(),1)] if len(g) else ['—','—']))
    return table(['Intervento','Scelte','Mature','Utili','Dannose','Pari','Atteso pb','Esito pb'],rows)
def prob():
    rows=[]
    for m in M:
        w=Z[(Z.m==m)&Z.valid]
        a=read('local').query("m==@m and sample=='all'").iloc[0]
        rows.append([m,len(w)]+[n(1.e6*t,1) for t in (a.error_p,a.error_zero,a.error_f,a.error_t)]+[diff(1.e4*a.gain_V,1),diff(1.e4*a.gain_T,1),n(1.e4*a.max_gain,1)])
    return table(['Area','Date','Errore V','Zero','Media','T','V pb','T pb','Massimo pb'],rows)
def years():
    y=read('years');rows=[]
    for m in M:
        z=y[y.m.eq(m)].set_index(['arm','part'])
        for arm in ['UNICA','V']:
            rows.append([m+' · '+arm]+[pct(z.loc[(arm,k),'ret']) for k in ('2024','2025','2026')]+[pct(z.loc[(arm,'24m'),'cagr'])])
    return table(['Area','2024','2025','2026¹','CAGR 24 mesi'],rows)
def orders():
    rows=[]
    for row in A.query("arm in ['UNICA','V'] & sc=='base'").itertuples():
        rows.append([row.m+' · '+row.arm,row.orders,row.stops,int(row.reentries),n(row.fees,0),n(row.turnover,1)+'×',pct(row.exposure)])
    return table(['Area','Ordini','Stop','Rientri','Attriti','Rotaz. annua','Investito'],rows)
def omit():
    rows=[]
    for t in R[R.arm=='V'].itertuples():
        z=O.query("m==@t.m and arm=='V' and date==@t.worst").iloc[0]
        rows.append([t.m,int(t.omit_n),int(t.omit_wins),diff(100*t.omit_min),diff(100*t.omit_max),t.worst,act[int(z.code)],diff(100*t.without_best3)])
    return table(['Area','Prove','Vince','Δ min','Δ max','Peggiore scelta','Azione','Senza 3¹'],rows)
def band():
    rows=[]
    for m in M:
        x=I.query("family=='primary' and ref=='UNICA' and m==@m").set_index('block')
        rows.append([m,diff(x.estimate.iloc[0]*100)]+[n(x.loc[j,'lo']*100)+' … '+n(x.loc[j,'hi']*100) for j in [6,3,12]])
    return table(['Area','Media','Blocco 6','Blocco 3','Blocco 12'],rows)
def missed():
    rows=[]
    for m in M:
        g=rd(D/f'nav_{m}.csv.gz').query("scenario=='base' & arm=='V'").set_index('date')
        for t in Z[(Z.m==m)&(Z.y==3)].itertuples():
            r=g.loc[t.date]
            rows.append([m+' · '+t.date,act[t.signal_V],act[int(r.action)],r.origin if pd.notna(r.origin) else '—',
                         diff(1.e4*t.v3,1),diff(1.e4*t.v4,1)])
    return table(['Area e data','Segnale libero','Scelta attiva','Dal','½ entrambi pb','Uscita pb'],rows)
def registry(m):
    rows=[]
    for t in Z[(Z.m==m)&Z.V.ne(0)].itertuples():
        u=O.query("m==@m & arm=='V' & date==@t.date").iloc[0]
        rows.append([t.date,t.a+' / '+t.b,act[t.V],diff(1.e4*t.forecast_V,1),
          diff(1.e4*t.early_V,1) if t.valid else '—',diff(1.e4*t.gain_V,1) if t.valid else '—',
          diff(100*u.impact),diff(100*u.over_U)])
    return '<details><summary>'+m+' · '+str(len(rows))+' decisioni</summary>'+table(['Data','Coppia','Azione','Atteso pb','Prima pb','Dopo pb','Impatto pp','Senza pp'],rows)+'</details>'
style+=""".hero{background:#e8f4f1;border-left:4px solid #08786d;padding:16px 19px;margin:12px 0}.hero p:last-child{margin-bottom:0}#sintesi tr td:not(:first-child){font-weight:600}.data strong{font-size:23px;display:block}.note{line-height:1.55}.pick .scroll{margin-top:9px}@media (max-width:570px){.data strong{font-size:18px}.data div{padding:10px 7px}.data{gap:6px}.data small{font-size:10px}#sintesi td,#sintesi th{padding:8px 4px}}"""
html=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET178 · Quanto vale intervenire?</title><style>{style}</style></head>
<body><main><header><div class="tag">Perseo ETF &nbsp; / &nbsp; ET178 A–E &nbsp; / &nbsp; 20 dicembre 2026</div>
<h1>Quando conviene ridurre i due ETF?</h1>
<div class="hero"><div class="tag">Decisione per il CAGR</div><p class="lead"><b>Conservare UNICA.</b> Stimare direttamente il beneficio dei tagli riduce il rendimento annuo composto nei tre panieri. In Europa il calo massimo si riduce di 6,82 punti a fronte di 0,70 punti di CAGR persi.</p></div>
<p class="note">Dal 2 gennaio 2024 al 2 novembre 2026 · 34 mesi di sviluppo · USA, Europa e Trade Republic separati. Simulazione storica D2 con costi di esecuzione e prima delle imposte.</p>
<div id="sintesi">{result()}</div>
<p class="note">Le prime due percentuali sono CAGR. Il calo massimo è misurato alle aperture. Gli scarti derivano dai risultati prima dell’arrotondamento.</p>
<nav><a href="#azioni">Decisioni</a><a href="#conto">Conti</a><a href="#allarmi">12 episodi</a><a href="#stress">Robustezza</a><a href="#registro">Registro</a><a href="#metodo">Metodo</a></nav></header>
<section id="azioni"><small>01 &nbsp; / &nbsp; Scelte e risultati</small><h2>Il modello interviene troppo spesso</h2>
<p>Su 111 piani, la regola V ne lascia invariati 30. Sugli altri 81 seleziona la prima azione con vantaggio stimato positivo e la conserva fino al rinnovo. In 80 piani la riduzione riguarda una quota attiva. Due interventi sono ancora privi di un esito locale completo, entrambi inclusi nel conto.</p>
<div class="data"><div><small>Utili</small><strong class="up">28</strong></div><div><small>Dannosi</small><strong class="dn">50</strong></div><div><small>Neutri</small><strong>1</strong></div></div>
{choice()}
<p>Il modello stimava in media <b>+27,1 punti base</b> sui 79 interventi maturi. Il beneficio osservato rispetto a UNICA era già negativo prima delle operazioni di rinnovo (−35,3) e resta negativo dopo (−31,9). Il peggioramento è quindi visibile già prima del rientro. Il confronto include anche l’andamento dei prezzi nella seduta successiva e non isola le sole commissioni.</p>
<p class="note">Un punto base (pb) vale 0,01%. Le misure locali usano il logaritmo del rapporto fra due patrimoni partiti dallo stesso stato. Qui ogni intervento pesa uguale. L’esito comprende una seduta dopo il rinnovo. Le singole prove si sovrappongono e non vanno sommate per ottenere il CAGR.</p>
<details><summary>Confronto con previsioni semplici e massimo a posteriori</summary>{prob()}
<p>Media per mese di origine su tutte le date mature e disponibili di ciascuna area. Errore quadratico medio dei quattro benefici moltiplicato per un milione, più basso è migliore. Zero presume che nessuna azione dia vantaggio. Media usa il guadagno medio storico per azione. T parte dai rendimenti previsti di ET177. Il massimo a posteriori presuppone di conoscere il futuro.</p>
<p>Su 33 mesi comuni, V riduce l’errore in 6 confronti su 9 e migliora il beneficio della scelta in 2 su 6. Nessun limite inferiore simultaneo positivo. Sulle sole date d’inizio piano i mesi comuni sono 29. Il solo miglioramento con limite inferiore positivo riguarda l’errore USA contro zero. Il vantaggio economico rimane incerto.</p></details></section>
<section id="conto"><small>02 &nbsp; / &nbsp; Dieci regole</small><h2>Come cambiano i risultati se limitiamo le scelte?</h2>
{select('metric',['CAGR','Δ punti','Calo massimo','Esposizione','Ordini'],[panel('base',x) for x in ['cagr','gain','maxdd','exposure','orders']])}
<p>V può mantenere, dimezzare il primo fondo, il secondo o entrambi, oppure uscire. N vieta l’uscita completa. S permette solo di ridurre un singolo fondo. H e X mettono a confronto il mantenimento con una sola azione. C richiede un vantaggio positivo anche nelle due metà storiche stimate separatamente. T usa le previsioni indirette. J è la regola combinata di ET177. F7 è il controllo storico.</p>
<h3>Patrimonio mensile su base 100</h3>
{select('path',M,[chart(m) for m in M])}
<p>Nessuna delle sette varianti nuove aumenta il CAGR in alcun paniere. Escludere l’uscita completa attenua la perdita di V negli USA e la amplia in Europa e TR. Richiedere conferma nelle due metà riduce a 44 le decisioni, senza recuperare il rendimento di UNICA. In 7 stime su 36 le due metà cronologiche di C condividono finestre dello stesso piano. La concordanza ha quindi un valore limitato.</p>
<details><summary>Anno per anno e primi 24 mesi</summary>{years()}<p class="note">¹ Rendimento da gennaio a ottobre 2026. CAGR dei primi 24 mesi fino all’apertura del 2 gennaio 2026.</p></details>
<details><summary>Stop, rientri, patrimonio investito e costi</summary>{orders()}<p class="note">Attriti in unità monetarie del conto. Rotazione annua calcolata come metà della somma degli importi assoluti divisi per il patrimonio all’apertura, per anno. L’esposizione è la media alle aperture.</p></details></section>
<section id="allarmi"><small>03 &nbsp; / &nbsp; Doppia perdita persistente</small><h2>Due segnali di uscita arrivano a scelta già presa</h2>
<p>Nei 12 episodi individuati a posteriori da ET177, dimezzare entrambi avrebbe aiutato in 11 casi. V propone 8 volte di mantenere, 2 di ridurre il secondo ETF e 2 di uscire. Entrambe le uscite arrivano dopo una riduzione sullo stesso piano. In quelle 12 date il conto mantiene una riduzione singola in 5 casi e la regola ordinaria negli altri 7.</p>
{missed()}<p class="note">Le ultime due colonne simulano un intervento isolato sullo stato di UNICA. I 12 episodi appartengono a 10 piani. Fra i 98 allarmi simultanei, 95 sono misurabili per ET178 e 95 per ET177, di cui 94 in comune. In Europa entra il 10 novembre 2025, con conto disponibile ma esito dei singoli ETF incompleto, ed esce il 15 ottobre 2026, senza apertura successiva al rinnovo.</p>
<p>Sulle 450 origini valutabili, dimezzare entrambi avrebbe aiutato 177 volte. In nessun caso è stata l’unica scelta migliore. V non la seleziona mai. L’obiettivo di massimo patrimonio può privilegiare le soluzioni estreme. Per confrontare benefici di protezione serve un criterio di rischio separato.</p></section>
<section id="stress"><small>04 &nbsp; / &nbsp; Robustezza</small><h2>Il risultato resiste al cambio di ipotesi?</h2>
<p>Scarto di CAGR rispetto a UNICA, in punti, nello stesso scenario.</p>
{select('cost',list(scs.values()),[panel(s,'gain') for s in scs])}
<p class="note">Base a 15 pb per lato più 1 per ordine. Costo a 30 pb per lato. Ritardo di una seduta. Congiunto con costo, ritardo e altri 10 pb sugli stop. Le previsioni rimangono fisse.</p>
<h3>Togliendo una scelta alla volta</h3>{omit()}
<p>Solo due omissioni in Europa ribaltano il confronto fra V e UNICA. Togliendo l’uscita del 10 febbraio 2025 il differenziale passa a +2,17 punti. Togliendo quella del 9 maggio 2025 passa a +0,05. Le due decisioni restano nel risultato ufficiale.</p>
<p class="note">Δ minimo e massimo in punti di CAGR. ¹ Ultima colonna in percentuale, crescita relativa annualizzata sui mesi residui dopo avere tolto i tre mesi più favorevoli a V in ciascun paniere.</p>
<h3>Intervalli simultanei al 95%</h3>{band()}
<p>Scarti log mensili annualizzati moltiplicati per 100. In USA la banda resta negativa con blocchi di 6 e 12 mesi, comprende zero con blocchi di 3. In Europa e TR comprende zero in tutti e tre i casi.</p>
<p class="note">12.000 ricampionamenti circolari con gli stessi mesi per tutti i panieri e 12 confronti simultanei di V contro UNICA, F7, J e T. Le sei varianti diagnostiche hanno una famiglia distinta. Le bande non correggono tutte le esplorazioni precedenti del progetto.</p></section>
<section id="registro"><small>05 &nbsp; / &nbsp; Verifica puntuale</small><h2>Le 81 decisioni del conto V</h2>
<p>Prima e dopo si riferiscono al rinnovo. Le ultime due colonne mostrano l’effetto dell’intervento sul CAGR e il differenziale su UNICA togliendolo. La simulazione di omissione lascia ferme tutte le altre scelte. Un trattino indica un dato ancora incompleto.</p>
{''.join(registry(m) for m in M)}</section>
<section id="metodo"><small>06 &nbsp; / &nbsp; Metodo e limiti</small><h2>Che cosa si poteva conoscere alla decisione</h2>
<p>Per ciascun paniere il modello usa prezzi e dati del conto di riferimento già disponibili, pesi, andamento dei due fondi, volatilità, correlazione e precedenti stop. Quattro regressioni ridge con penalità 0,25 sono aggiornate ogni trimestre usando solo esiti conclusi prima dell’inizio del trimestre. La prima verifica è a inizio piano, le successive ogni cinque sedute locali. I due ETF sono scambiati simmetricamente nel campione di stima.</p>
<p>Dal 2020, 1.161 origini e 5.805 simulazioni con identico stato preapertura per ogni cinquina. Dal 2024, 479 origini di cui 465 con regressori completi e 450 anche con esito maturo. Il conto include tutti i piani. Le azioni su un ETF modificano i pesi prima delle protezioni. Il dimezzamento congiunto e l’uscita agiscono sull’esposizione residua dopo le protezioni. Liquidità infruttifera.</p>
<p>Verificati 120 conti, 26.300 eseguiti simulati nel periodo, 36 confronti giornalieri e di ordini con ET177, 206 omissioni per V, N e C. Nel caso base sono presenti una valutazione con prezzo precedente in Europa e due su TR per ciascuno dei conti UNICA e V.</p>
<details><summary>Controlli cronologici aggiuntivi</summary><p>Troncando o alterando il futuro, 30 verifiche confermano le stime. Altre 60 prove ricalcolano da zero il motore con prezzi successivi modificati, a piani e decisioni fissi. Gli ordini, le posizioni, le protezioni e il patrimonio alla data di controllo coincidono sempre. In 28 delle 30 prove che alterano subito l’apertura seguente cambia il risultato dell’intervallo che termina a tale apertura, registrato sulla riga di partenza. Conservando anche la seduta seguente, le 30 verifiche riproducono l’intera riga. I campi di risultato futuro non sono regressori. I piani a monte restano quelli storici.</p></details>\n<div class="box"><b>Condizione per proseguire.</b> Il piano richiedeva almeno +0,50 punti di CAGR in ogni area, tenuta negli stress, robustezza e supporto statistico. V manca la soglia in tutti i panieri. Conservare i pesi e le protezioni di UNICA. E14 resta candidata. Il controllo di calibrazione L03 prosegue come ipotesi separata per piani nuovi.</div>
<p>Storico di sviluppo riutilizzato. La disponibilità originaria degli strumenti e la completezza dei rendimenti totali rimangono da verificare. I risultati simulati non sono una previsione di rendimento.</p></section>
<footer>Perseo · Ricerca ETF &nbsp; / &nbsp; <a href="https://github.com/AM1975MA/Test/blob/5f29e5b492517e797aaa766e0a9b37d3b2a81c50/docs/perseo/esperimenti/2026-12-20_ET178ABCDE_v1.md">Piano registrato</a> · <a href="https://github.com/AM1975MA/Test/blob/b2e26bda8ced657b76c2887d455a73ff16b336fe/research/perseo_20261124/et/et178/decisions.csv">Decisioni congelate</a> · <a href="https://github.com/AM1975MA/Test/blob/1fad836bd8b32d614e6f1fe0f91849fce7c8a10b/research/perseo_20261124/et/et177/README.md">ET177</a></footer></main></body></html>"""
(D/'Perseo_ET178.html').write_text(html,encoding='utf-8')
