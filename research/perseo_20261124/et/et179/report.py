"""Rapporto offline ET179 dai risultati replicati."""
from shared import *
from html import escape
P=read('gains');F=read('predictive');B=read('bands_prediction')
E=read('episodes');G=read('changes');O=read('ordering')
r=rd(D/'monthly.csv.gz').query("scenario=='base'").pivot(index=['market','month'],columns='arm',values='log').reset_index().rename(columns={'market':'m'})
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
def chart(m):
    sub=r[r.m==m];data={k:100*np.exp(np.r_[0,np.cumsum(sub[k].values)]) for k in ('UNICA','H11','H21')}
    colors=['#142e47','#c24a34','#04786c']
    vmin=np.floor(min(v.min() for v in data.values())/25)*25
    vmax=np.ceil(max(v.max() for v in data.values())/25)*25
    x=lambda i:43+487*i/34
    y=lambda v:207-183*(v-vmin)/(vmax-vmin)
    s='<svg viewBox="0 0 553 243" role="img" aria-label="Patrimonio normalizzato, '+m+'">'
    for v in np.linspace(vmin,vmax,5):
        h=y(v)
        s+=f'<path d="M43 {h} H533" stroke="#e1e6e9"/><text x="35" y="{h+4}" text-anchor="end">{n(v,1) if v%1 else int(v)}</text>'
    for i,c in zip([0,12,24,34],['gen 24','gen 25','gen 26','nov 26']):
        s+=f'<text x="{x(i)}" y="228" text-anchor="middle">{c}</text>'
    for (key,vals),color in zip(data.items(),colors):
        s+='<polyline '+('stroke-dasharray="5 4" ' if key=='H21' else '')+'stroke-linejoin="round" fill="none" stroke="'+color+'" stroke-width="2.6" points="'+' '.join(f'{x(i):.2f},{y(v):.2f}' for i,v in enumerate(vals))+'"/>'
        for i,v in enumerate(vals):
            stamp='02/01/2024' if i==0 else 'Fine '+sub.month.iloc[i-1]
            s+=f'<circle cx="{x(i)}" cy="{y(v)}" r="3" fill="{color}" fill-opacity="0.05"><title>{stamp} · {n(v)}</title></circle>'
    s+='</svg>'
    s+='<div class="key">'+''.join(f'<span style="color:{col}">● {label} <b>{n(v[-1],1)}</b></span>' for label,col,v in zip(['UNICA','Fasce','Continua'],colors,data.values()))+'</div>'
    return s
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#142e47;font:16px/1.53 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-variant-numeric:tabular-nums}main{max-width:920px;margin:auto;background:white;padding:35px 52px 44px}header{border-top:5px solid #11766d;padding:18px 0 4px}small,.tag{font-weight:700;letter-spacing:.11em;font-size:12px;color:#07695e;text-transform:uppercase}h1{font-size:clamp(31px,5vw,47px);line-height:1.04;letter-spacing:-.043em;margin:19px 0}h2{font-size:24px;line-height:1.18;letter-spacing:-.025em;margin:8px 0 13px}h3{font-size:18px;margin:17px 0 6px}p{margin:9px 0 15px}.lead{font-size:19px;color:#2d4859}.note,footer{font-size:14px;color:#536879}.box{padding:14px 18px;background:#edf6f3;border-left:4px solid #107368;margin:17px 0}.box b,.up{color:#006f5b}.up,.dn{font-weight:650}.dn{color:#a73524}section{border-top:1px solid #dae1e2;padding:25px 0 18px}nav{display:flex;flex-wrap:wrap;gap:14px;margin:14px 0 18px}a{color:#04665d;text-underline-offset:3px}nav a{font-size:14px}.scroll{overflow-x:auto;margin:15px 0}table{border-collapse:collapse;font-size:15px;width:100%;white-space:nowrap}th,td{text-align:right;padding:10px 8px;border-bottom:1px solid #e6eaed}th{background:#edf1f3;color:#344f60;font-size:13px}td:first-child,th:first-child{text-align:left;font-weight:bold}tbody tr:hover{background:#f4f8f6}.pane{display:none}.pick{margin-top:14px}.pick input{position:absolute;opacity:0;width:1px;height:1px}.pick label{display:inline-block;background:#eaf0f1;padding:7px 14px;margin:0 6px 6px 0;border-radius:20px;cursor:pointer;font-size:14px;font-weight:650}.pick input:checked+label{background:#173651;color:white}.pick input:focus-visible+label{outline:2px solid #138c7a;outline-offset:2px}.key{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;font-size:14px}svg{width:100%;max-height:336px;display:block;margin:10px auto 0}svg text{font:12px Arial;fill:#536879}circle:hover{fill-opacity:1;r:5}summary{cursor:pointer;color:#04665d;font-weight:650;padding:9px 0}details{margin-top:8px}footer{border-top:2px solid #dfe7ea;padding-top:12px}ul{padding-left:22px}li{margin:7px 0}@media(max-width:650px){main{padding:18px 15px}h2{font-size:22px}header .tag{font-size:11px}.lead{font-size:17px}table{font-size:13px}td,th{padding:9px 6px}th{font-size:12px}.pick label{font-size:13px;padding:7px 10px}.note,.key{font-size:13px}.key{gap:9px}nav{gap:10px}.scroll{border-right:1px solid #e7ecec}td:first-child,th:first-child{position:sticky;left:0;background:#f4f7f8}}@media(max-width:520px){#conto .pane table{font-size:clamp(10px,3.2vw,14px)}#conto .pane th,#conto .pane td{padding:9px 3px}#conto .pane th{font-size:11px}}@media print{body{background:white}main{padding:0}nav,.pick input,.pick label{display:none}.pane{break-inside:avoid}section{break-inside:auto}h2{break-after:avoid}.scroll,details{break-inside:avoid}body,table{font-size:12px}}"""
style+=""".banner{background:#e8f4ef;border-left:5px solid #0d7766;margin:18px 0;padding:13px 20px}.banner p{margin:4px 0 7px}.kpi{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:20px}.kpi div{padding:10px 15px;border-radius:8px;background:#f0f4f8}.kpi b{font-size:23px;display:block}.kpi span{font-size:13px;color:#425870}.pill{border-radius:8px;padding:8px 12px;font-size:13px;background:#fff2df;color:#714614}.pick input:focus-visible+label{outline:2px solid #4680bd}td:first-child{white-space:nowrap}h1{max-width:710px}p.note{line-height:1.55}.px{font-weight:bold}.small{font-size:13px}.tick{display:block;color:#546576;font-weight:400;font-size:12px}.wrap{white-space:normal}summary{cursor:pointer;color:#07695e;font-weight:650}nav{gap:12px}#azioni th:first-child{min-width:110px}.key b{font-weight:700}@media(max-width:520px){.kpi{gap:5px}.kpi div{padding:9px 7px}.kpi b{font-size:19px}.kpi span{font-size:12px}.banner{padding:12px 14px}table{font-size:13px}th,td{padding:9px 6px}th{font-size:11px}.banner .lead{font-size:17px}.pick label{padding:7px 10px}#esito td,#esito th{padding:9px 4px}}"""
def overview(sc):
    rows=[]
    for m in M:
        a=P[(P.sc==sc)&(P.m==m)].set_index('arm').cagr
        rows.append([m,'<b>'+pct(a.UNICA)+'</b>',pct(a.H11),pct(a.H21),diff(100*(a.H21-a.H11)),diff(100*(a.H21-a.UNICA))])
    return table(['Area','UNICA','Fasce','Continua','Δ fasce','Δ UNICA'],rows)
def skill(ref):
    u=F[F.ref.eq(ref)].set_index(['group','m'])
    names=['Universo','Altri ETF','Coppia F7','Favorito','Compagno']
    return table(['Gruppo']+M,[[lab]+[diff(100*u.loc[(g,m),'rel'])+'%' for m in M] for lab,g in zip(names,['all','other','F7','fav','mate'])])
def detail(m):
    p=P[P.sc.eq('base')&P.m.eq(m)].set_index('arm');a=read('accounts').query("sc=='base' & m==@m").set_index('arm')
    keys=['UNICA','H11','H21','N','K','R','M1','M2','H01','F7']
    labels=['UNICA','H11 · Fasce','H21 · Continua','N · Nuovi','K · Comuni','R · Rimossi','M1 · Saldo a fasce','M2 · Saldo continuo','H01 · Grezza','F7']
    return chart(m)+table(['Regola','CAGR','Δ UNICA','Calo max','Ordini','Stop','Investito'],[
     [name,pct(p.cagr[k]),diff(100*p.vs_U[k]),pct(p.dd[k]),int(p.orders[k]),int(a.stops[k]),pct(p.exposure[k])] for k,name in zip(keys,labels)])
def episodes():
    rows=[]
    for t in E.query("arm=='H21'").itertuples():
        rows.append([t.m+' · '+pd.Timestamp(t.date).strftime('%d/%m/%y')+'<span class="tick">'+escape(t.fav)+' / '+escape(t.mate)+'</span>',
          'Aggiunto' if t.category=='N' else 'Rimosso',n(10000*t.risk1,2),n(10000*t.risk2,2),diff(100*t.fav_spread),diff(100*t.impact,3)])
    return table(['Data e coppia','Taglio','Prima pb','Dopo pb','Scarto ETF','Δ CAGR'],rows)
def limits():
    iv=read('bands_economic').query("ref=='H21-H11'")
    fmt=lambda x:n(100*x.lo,3)+' … '+n(100*x.hi,3)
    return table(['Area','Media','6 mesi','3 mesi','12 mesi'],[[m,diff(100*iv[iv.m.eq(m)].estimate.iloc[0],3)]+
            [fmt(iv[iv.m.eq(m)&iv.block.eq(b)].iloc[0]) for b in (6,3,12)] for m in M])
def brier():
    z=B.query("ref=='ET130' and block==6")
    return table(['Area','Campione','Δ Brier','Limite inf.','Limite sup.'],[[t.m,'Universo' if t.family=='A' else 'Coppia',diff(t.estimate,6),n(t.lo,6),n(t.hi,6)] for t in z.itertuples()])
def coverage():
    x=read('reproduction').groupby('m').n.sum()
    return table(['Area','Previsioni','Valide','Sui titolari','Mesi'],[[m,int(x[m]),int(y.loc['all','n']),int(y.loc['F7','n']),int(y.loc['all','months'])] for m in M for y in [F[(F.m==m)&(F.ref=='ET130')].set_index('group')]])
html=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET179 · L03 dalla previsione al CAGR</title><style>{style}</style></head>
<body><main><header><div class="tag">Perseo ETF &nbsp; / &nbsp; ET179 A–E &nbsp; / &nbsp; 20 dicembre 2026</div>
<h1>La calibrazione migliora le scelte sui due ETF?</h1>
<div class="banner"><p class="lead"><b>Conservare UNICA.</b> La calibrazione continua migliora la previsione media sull’universo, ma cambia solo cinque scelte di peso. Le due modifiche favorevoli riguardano un singolo piano negli USA e uno su Trade Republic. Le altre tre peggiorano il risultato europeo.</p></div>
<p class="pill"><b>Storico di sviluppo.</b> Zero piani prospettici verificabili. Il test futuro rimane aperto.</p>
<p class="note">Dal 2 gennaio 2024 al 2 novembre 2026 · USA, Europa e Trade Republic separati · CAGR dopo gli attriti e prima delle imposte.</p>
<div class="kpi"><div><b>55.088</b><span>Previsioni riprodotte</span></div><div><b>5 / 102</b><span>Scelte cambiate</span></div><div><b>2 / 5</b><span>Cambi utili</span></div></div>
<nav><a href="#esito">CAGR</a><a href="#errore">Previsioni</a><a href="#azioni">I cinque casi</a><a href="#conti">Conti</a><a href="#rigore">Controlli</a></nav></header>
<section id="esito"><small>01 &nbsp; / &nbsp; Risultato economico</small><h2>Due confronti per distinguere il contributo di L03</h2>
<p>«Fasce» e «Continua» applicano la stessa regola di riduzione del peso e la stessa stima della perdita. Cambia solo il modo di stimare la probabilità di uno scostamento ampio. UNICA è il riferimento operativo del progetto.</p>
{select('sc',['Base','Costo 30 pb','Ritardo','Congiunto'],[overview(s) for s in ['base','cost','lag','joint']])}
<p class="note">Le ultime due colonne riportano i punti di CAGR della calibrazione continua rispetto alle fasce e a UNICA, calcolati prima dell’arrotondamento. Le tabelle larghe scorrono orizzontalmente.</p>
<p>In Europa, H21 guadagna 0,34 punti rispetto a UNICA. La versione per fasce H11 ne guadagna 0,92. Il passaggio alla calibrazione continua costa 0,57 punti. Togliendo l’intervento comune del 1° luglio 2024, il margine di H21 su UNICA diventa −0,04 punti. Negli altri due panieri H21 migliora rispetto a H11, ma resta sotto UNICA.</p>
<p class="note">Simulazione con 15 punti base (pb) per lato e 1 per ordine. Lo scenario di costo usa 30 pb, quello di ritardo sposta le operazioni di una seduta, il congiunto applica entrambi e aggiunge 10 pb sugli stop.</p></section>
<section id="errore"><small>02 &nbsp; / &nbsp; Previsione</small><h2>Dove si concentra la riduzione dell’errore?</h2>
<p>L03 stima la probabilità che al rinnovo un ETF si discosti dalla mediana dei rappresentanti di almeno cinque punti percentuali, in una direzione qualsiasi. Il segno resta quello di ET90. Una stima migliore della frequenza di questi eventi può lasciare invariata la scelta del fondo.</p>
<p><b>Riduzione percentuale dell’errore Brier.</b> Valori positivi indicano un miglioramento. Ogni mese pesa allo stesso modo nell’area.</p>
{select('pred',['Rispetto a ET130','Rispetto a ET90'],[skill('ET130'),skill('ET90')])}
<p>Negli USA l’errore scende fra gli altri ETF e sale sulla coppia. Su TR il favorito peggiora dell’1,84%, mentre il compagno migliora del 4,37%. In Europa l’errore medio scende su entrambi, ma le tre modifiche del peso sono sfavorevoli.</p>
<div class="box"><b>Un limite della calibrazione continua.</b> Rispetto alle probabilità grezze, la trasformazione conserva l’ordine per ampiezza in tutti i 102 piani, con 10.307 nuovi pareggi tra coppie di ETF. Può cambiare la distanza fra i due rischi stimati e far superare una soglia di intervento. La graduatoria ORIG rimane fissa.</div>
<details><summary>Copertura e bande simultanee</summary>{coverage()}
<p>Il mancato completamento della finestra di ottobre in USA e TR esclude 1.651 previsioni dal punteggio. Altri 1.167 casi non hanno prezzi o volumi idonei. Restano 52.270 esiti, fra cui 200 sui due titolari. Tutti i 102 piani restano nel conto.</p>
{brier()}<p class="note">Differenze assolute di Brier fra ET130 e la calibrazione continua sui 33 mesi comuni, blocchi di sei mesi. L’Europa ha 34 mesi nelle stime separate. Solo TR sull’intero universo ha entrambi i limiti sopra zero. Sulle coppie tutti gli intervalli includono zero.</p></details></section>
<section id="azioni"><small>03 &nbsp; / &nbsp; Scelte diverse</small><h2>Cinque cambi spiegano tutto il divario</h2>
<p>Si dimezza lo scostamento del peso dal 50% se la perdita relativa attesa del favorito supera quella del compagno di oltre 30 pb. Ad esempio il 75/25 passa al 62,5/37,5. Su 102 piani le regole concordano in 97 casi, con 38 tagli comuni e 59 mantenimenti.</p>
{episodes()}
<p class="note">Il primo codice è il favorito. Prima e dopo indicano la differenza di rischio prevista con fasce e continua. Lo scarto ETF è il rendimento del favorito meno quello del compagno nel mese P01, in punti. L’ultima colonna è il contributo al CAGR in punti, rimettendo la singola decisione di H11 nel percorso H21. I contributi non sono additivi.</p>
<p>Il 3 gennaio 2025 negli USA è utile lasciare il peso al favorito. Il 2 luglio 2024 su TR è utile ridurlo. Eliminando il rispettivo cambiamento il vantaggio su H11 si azzera. In Europa rimuovere un cambio alla volta lascia lo scarto fra −0,51 e −0,20 punti.</p></section>
<section id="conti"><small>04 &nbsp; / &nbsp; Percorsi mensili</small><h2>Patrimonio su base 100 e confronto delle regole</h2>
{select('area',M,[detail(m) for m in M])}
<p class="note">H01 usa la probabilità grezza. K applica i soli tagli comuni, N solo quelli aggiunti, R solo quelli rimossi. M1 e M2 usano il saldo previsto di rialzi, ribassi e fascia centrale. F7 fornisce la coppia. I piani intermedi di TR possono abbreviare un intervento. La linea tratteggiata della calibrazione continua può sovrapporsi a quella per fasce.</p>
<p>Applicando solo i tre tagli aggiunti si ottengono 0,00 / −0,20 / +0,72 punti rispetto a UNICA. Su TR il risultato dipende dal solo intervento del 2 luglio 2024. Passando da M1 a M2 il CAGR varia di 0,00 / −0,47 / 0,00 punti.</p>
<h3>Incertezza sul passaggio dalle fasce alla continua</h3>{limits()}
<p class="note">Scarto logaritmico mensile annualizzato × 100. Intervalli simultanei al 95% con 12.000 ricampionamenti circolari di mesi sincronizzati. Dodici confronti economici. Le colonne con blocchi di 3, 6 e 12 mesi mostrano la sensibilità. La dipendenza da una sola decisione rimane decisiva negli USA e su TR.</p></section>
<section id="rigore"><small>05 &nbsp; / &nbsp; Prospettiva e controlli</small><h2>Che cosa manca per confermare L03</h2>
<p>L’ultimo piano mensile P01 nel fascicolo è di ottobre 2026. La valorizzazione del 2 novembre e il segnale di portafoglio europeo non documentano un intero universo P01 con previsione L03 depositata prima dell’apertura. Nessuna previsione di novembre o dicembre è stata ricostruita a posteriori.</p>
<p>Per la verifica futura occorrono universo e titolari originali, stato della stima, calendario, deposito verificabile prima dell’apertura ed esiti maturi. I 28 test tecnici usano dati sintetici e non entrano nelle statistiche. Nessuna raccolta automatica è stata attivata.</p>
<p>I 120 conti includono 24.950 ordini simulati nel periodo. Gli 84 percorsi già disponibili in ET174 coincidono nelle verifiche di patrimonio, pesi e ordini. La replica da una cartella separata ha riprodotto i 45 file di risultato. La disponibilità originaria e la completezza dei rendimenti totali restano da verificare.</p>
<div class="box"><b>Decisione.</b> Mantenere invariati pesi e protezioni di UNICA. E14 resta candidata. Il miglioramento medio non soddisfa i criteri sui due titolari. I confronti economici falliscono i requisiti di rendimento e robustezza. Storico già esaminato, nessuna promozione.</div></section>
<footer>Perseo ETF &nbsp; / &nbsp; <a href="https://github.com/AM1975MA/Test/blob/f2242fb2808b167b864ec2530f5e818e80ff781f/docs/perseo/esperimenti/2026-12-20_ET179ABCDE_v1.md">Piano registrato</a> · <a href="https://github.com/AM1975MA/Test/blob/c7dc40a364ffc2b3c771d1c93992512295d4b17d/research/perseo_20261124/et/et179/decisions.csv">Scelte congelate</a> · <a href="https://github.com/AM1975MA/Test/blob/711f05f81d40523776e4bbd5a5224cf2a9d30286/research/perseo_20261124/et/et174/README.md">ET174</a> · <a href="https://github.com/AM1975MA/Test/blob/405dc7ee89c721cee472a0ffd3cb6e4593b36872/research/perseo_20261124/et/et178/CHAT_ETF.md">Ricerca ET172–178</a></footer>
</main></body></html>"""
(D/'Perseo_ET179.html').write_text(html,encoding='utf-8')
