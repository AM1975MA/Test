"""Stand-alone research report in Italian. Build from the verified private run in et/."""
from pathlib import Path
import math
import pandas as pd,numpy as np
from html import escape
D=Path('et173')
M=['USA','EU','TR']
def read(n):return pd.read_csv(D/n,float_precision='round_trip')
ac=read('accounts.csv');ca=ac[ac.sc=='base']
W=read('weight_paths.csv');W=W[(W.period==58)&(W.sc=='base')]
Z=read('ranking.csv');Z=Z[Z['sample']=='all'].set_index('m')
V=read('deltas.csv');V=V[(V.arm=='R')&(V.ref=='UNICA')]
J=read('intervals.csv');J=J[J.block==6]
L=pd.read_csv(D/'layers.csv',sep='|')
E=pd.read_csv(D/'ET130_source.csv',sep=';',decimal=',')
def num(x,d=2,plus=False):
    if pd.isna(x):return 'n.d.'
    return (('{:+' if plus else '{:')+',.'+str(d)+'f}').format(x).replace(',','x').replace('.',',').replace('x','.').replace('-','−')
def pct(x):return num(100*x)+'%'
def diff(x):return num(100*x,2,True)
def ink(x):return '<span class="'+('neg' if x<0 else 'pos')+'">'+diff(x)+'</span>'
def tab(labels,rows):
    headers=''.join('<th scope="col">'+x+'</th>' for x in labels)
    body=''.join('<tr><th scope="row">'+str(r[0])+'</th>'+''.join('<td>'+str(c)+'</td>' for c in r[1:])+'</tr>' for r in rows)
    return '<div tabindex="0" class="scroll"><table><thead><tr>'+headers+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def details(title,body):return '<details><summary>'+title+'</summary><div class="inside">'+body+'</div></details>'
def h2(n,title):return '<h2><i>'+n+'</i>'+title+'</h2>'
def curve(m):
    a=read('weight_month_'+m+'.csv.gz');f=a[a.scenario=='base'].pivot(index='month',columns='arm',values='log')
    series=np.exp(np.vstack([np.zeros((1,3)),f[['U','B','P']].to_numpy().cumsum(0)]))*100
    assert np.allclose(series[-1],(W[W.m==m].set_index('arm').loc[['U','B','P'],'final']/W[W.m==m].set_index('arm').loc[['U','B','P'],'initial'])*100)
    top=math.ceil(series.max()/100)*100
    def X(i):return 37+i*302/58
    def Y(v):return 12+147*(1-v/top)
    svg=f'<svg role="img" aria-label="Patrimonio {m} partendo da 100" viewBox="0 0 352 190">'
    for val in [0,top/2,top]:
        y=Y(val);svg+=f'<path d="M37,{y} H339" stroke="#dbe4e4"/><text x="30" y="{y+4}" text-anchor="end">{val:.0f}</text>'
    for i,yr in [(0,'2022'),(24,'2024'),(48,'2026')]:
        svg+=f'<text x="{X(i)}" y="178" text-anchor="middle">{yr}</text>'
    for j,col,w,style in [(2,'#8290a1',1.8,''),(1,'#c67525',1.9,'stroke-dasharray="4 2"'),(0,'#006c63',2.4,'')]:
        pts=' '.join(f'{X(i):.2f},{Y(x):.2f}' for i,x in enumerate(series[:,j]))
        svg+=f'<polyline points="{pts}" stroke="{col}" stroke-width="{w}" {style} fill="none" stroke-linejoin="round"/>'
    return f'<figure><figcaption>{m} <strong>{num(series[-1,0],1)}</strong></figcaption>'+svg+'</svg></figure>'
style="""*{box-sizing:border-box}html{font-size:16px;background:#f3f5f4;color:#142e38;font-family:system-ui,Arial,sans-serif;line-height:1.55}body{max-width:1072px;margin:0 auto;padding:32px 38px 70px}header{border-top:5px solid #006c63;padding:15px 0 12px}.eyebrow,nav,figcaption{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.eyebrow,small{font-size:.77rem;letter-spacing:.085em;text-transform:uppercase;font-weight:750;color:#006c63}h1{font-size:clamp(2rem,4.4vw,3.55rem);line-height:1.06;font-weight:720;letter-spacing:-.043em;max-width:880px;margin:30px 0 16px}.lead{font-size:1.13rem;max-width:840px}p{margin:12px 0}nav{justify-content:flex-start;gap:24px;padding-top:10px;font-size:.88rem}a{color:#00675e;text-decoration-thickness:1px;text-underline-offset:3px}section{margin-top:32px;background:white;padding:28px 32px;border:1px solid #dde4e3;border-radius:12px}h2{display:flex;align-items:baseline;line-height:1.18;font-size:1.6rem;letter-spacing:-.03em;margin:0 0 16px}i{font-style:normal;font-size:.87rem;font-weight:700;color:#007266;margin-right:13px;letter-spacing:0}h3{font-size:1.1rem;margin-top:24px}b,strong{font-weight:680}.note,footer,.legend{font-size:.86rem;color:#48616b}.scroll{overflow-x:auto;margin:15px 0;max-width:100%}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:.91rem;white-space:nowrap}td,th{padding:10px;text-align:right;border-bottom:1px solid #dfe7e7}th:first-child{text-align:left}tbody th{font-weight:650}thead{background:#edf4f3;color:#385761;font-size:.84rem}tbody tr:last-child>*{border-bottom:0}.pos{color:#00695e;font-weight:700}.neg{color:#a5362b;font-weight:700}.charts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px}.charts svg{width:100%;height:auto;overflow:visible}.charts text{font-size:12px;fill:#536875;font-variant-numeric:tabular-nums}.charts figure{margin:12px 0 0;padding:13px 10px 0;background:#f8faf9;border-radius:6px}figcaption{font-size:.9rem;font-weight:650}figcaption strong{color:#006c63;font-size:1.22rem}.legend{display:flex;gap:16px;flex-wrap:wrap;justify-content:center}.legend span:before{display:inline-block;width:20px;content:'';border-top:3px solid;margin-bottom:4px;margin-right:6px}.legend span:nth-child(1){color:#006c63}.legend span:nth-child(2){color:#a75812}.legend span:nth-child(2):before{border-top-style:dashed}.legend span:nth-child(3):before{border-color:#8290a1}aside{background:#e8f4ef;padding:15px 19px;border-left:3px solid #127466;margin:18px 0 6px}details{border-top:1px solid #d7e2e0}summary{cursor:pointer;line-height:1.45;padding:14px 0;font-weight:650}summary::marker{color:#006c63}summary span{font-size:.88rem;color:#45616a;font-weight:500;float:right}.inside{padding:2px 0 18px;font-size:.95rem}footer{margin-top:24px}.wide{font-weight:650;color:#006c63}.mobile{display:none}@media(max-width:720px){.mobile{display:block}body{padding:14px 12px 40px}header{padding-left:6px;padding-right:6px}section{padding:20px 14px;margin-top:18px}.charts{grid-template-columns:1fr;gap:0}h2{font-size:1.37rem}nav{gap:12px}.lead{font-size:1rem}td,th{padding:8px 7px}summary span{display:block;float:none;margin-left:17px}table,thead{font-size:.81rem}aside{padding:11px 12px}thead th:first-child,tbody th:first-child{position:sticky;left:0;background:#f3f7f6}.legend{gap:10px;font-size:.78rem}}@media print{body{padding:0}html{background:white;font-size:11pt}nav{display:none}.charts{grid-template-columns:repeat(3,minmax(0,1fr))}section{padding:10px;border:none}table,thead{font-size:8pt}figure,tr,details,h2,aside{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}summary span{float:none;margin-left:12px}}"""
body="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET173 | Selezione e pesi</title><style>"""+style+"""</style><body>
<header><div class="eyebrow"><span>Perseo &nbsp; / &nbsp; Ricerca ETF</span><span>ET173 A–F &nbsp; · &nbsp; 19 dic 2026</span></div>
<h1>I pesi di UNICA migliorano il CAGR storico. Il nuovo criterio di scelta non supera la verifica.</h1>
<p class="lead">Sui 58 mesi disponibili UNICA supera le altre tre regole di peso testate in tutti i panieri. Cambiare un titolare in base al rendimento residuo previsto penalizza gli USA. I piccoli guadagni in EU e TR dipendono da singole decisioni.</p>
<span class="mobile note">Scorri le tabelle in orizzontale per leggere tutte le colonne.</span><nav><a href="#pesi">Pesi</a><a href="#scelte">Selezione</a><a href="#stress">Stress e omissioni</a><a href="#layer">15 layer</a><a href="#metodo">Metodo</a></nav></header>"""
body+='<section id="pesi">'+h2('01','Cosa valgono i pesi a parità di ETF')
body+='<p>Gennaio 2022 – ottobre 2026. Il CAGR è la crescita annua composta al netto dei costi simulati e prima delle imposte. Le quattro prove differiscono solo quando i due ETF hanno entrambi peso positivo. La quota liquida obiettivo resta invariata.</p>'
rows=[]
for m in M:
    s=W[W.m==m].set_index('arm')
    rows.append([m,pct(s.cagr.P),pct(s.cagr.B),'<b>'+pct(s.cagr.U)+'</b>',pct(s.cagr.I),ink(s.cagr.U-s.cagr.P)])
body+=tab(['Paniere','50/50','2/3 e 1/3','UNICA','Pesi invertiti','Δ sul 50/50 · pp'],rows)
body+='<p class="note">UNICA assegna due terzi al favorito. Con la doppia conferma a 21 e 126 sedute passa a 75/25. Invertire i pesi conserva la concentrazione e sposta il peso maggiore sull’altro ETF.</p>'
body+='<div class="charts">'+''.join(curve(m) for m in M)+'</div><div class="legend"><span>UNICA</span><span>2/3 e 1/3</span><span>50/50</span></div>'
body+='<p class="note">Patrimonio alle prime aperture mensili, valore iniziale 100. Il numero in alto è il valore finale di UNICA al 2 novembre 2026. Ogni grafico ha la sua scala. Gli scarti sono in punti percentuali (pp), calcolati prima degli arrotondamenti.</p>'
body+='<aside><b>Il costo in termini di rischio.</b> Rispetto al 50/50, la perdita massima di UNICA aumenta di 1,58 punti negli USA, 3,27 in Europa e 1,63 su TR. Il 75/25 selettivo aggiunge 3,30 / 0,85 / 1,16 punti annui al peso di base. In TR questo contributo diventa negativo senza i tre mesi più favorevoli.</aside>'
WE=read('weight_effects.csv');WE=WE[(WE.sc=='base')&(WE.period==58)]
wd=read('weight_direction.csv');wd=wd[wd.group=='all'].set_index('m')
rows=[]
for m in M:
    z=WE[WE.m==m].set_index('contrast');w=W[W.m==m].set_index('arm')
    rows.append([m,str(wd.wins[m])+'/'+str(wd.valid[m]),ink(z.dcagr.BP),ink(z.dcagr.UB),pct(w.maxdd.P),pct(w.maxdd.U)])
body+=details('Quanto conta scegliere il favorito?',tab(['Paniere','Vittorie','2/3 vs ½ · pp','UNICA vs 2/3 · pp','Calo 50/50','Calo UNICA'],rows)+
'<p>Il favorito viene confrontato con l’altro titolo da un’apertura di piano alla successiva, prima degli attriti. TR include 20 piani intermedi sui 58 mesi. La frequenza di vittoria da sola non misura l’ampiezza dei guadagni. Le differenze di CAGR si riferiscono al conto intero.</p><p>Nel 2022–23 il peso di base perde 0,85 punti rispetto al 50/50 negli USA e il rafforzamento perde 0,09 punti rispetto al peso di base in EU. I nove intervalli simultanei sulla crescita logaritmica comprendono zero. Le differenze osservate restano esplorative.</p>')
body+='</section><section id="scelte">'+h2('02','La selezione per residuo a venti sedute')
body+='<p>Gennaio 2024 – ottobre 2026, 34 rinnovi mensili. Il residuo misura la componente del rendimento che resta dopo aver sottratto le esposizioni al mercato e al gruppo statistico. Tra due ETF simili vince la previsione che ordina correttamente i rendimenti totali successivi.</p>'
rows=[]
for m in M:
    z=Z.loc[m];q=J[(J.m==m)&(J.family=='rank')&(J.ref=='50')].iloc[0]
    rows.append([m,num(z.scored,0)+' / '+num(z.available,0),pct(z.orig),pct(z.R),pct(.5+q.lo)+' – '+pct(.5+q.hi)])
body+=tab(['Paniere','Coppie valide / previste','ORIG','Residuo','Intervallo 95%'],rows)
body+='<p class="note">Media di 34 percentuali mensili. Il 50% indica parità con il caso. Le coppie condividono titoli e date. I 112.973 confronti osservati non costituiscono altrettante prove indipendenti.</p>'
body+='<h3>Il passaggio al conto</h3><p>Una sola sostituzione per piano se il margine previsto supera 30 punti base. Gli altri pesi seguono gli stessi importi relativi delle posizioni di UNICA. I nuovi ETF sono soggetti a stop e rientri del simulatore.</p>'
rows=[]
for m in M:
    q=ca[ca.m==m].set_index('arm')
    rows.append([m,str(dict(USA=7,EU=1,TR=15)[m]),pct(q.cagr.UNICA),pct(q.cagr.R),ink(q.cagr.R-q.cagr.UNICA),pct(q.cagr.NEAR)])
body+=tab(['Paniere','Cambi','UNICA','Residuo','Δ CAGR · pp','Più simile'],rows)
body+='<p>Il controllo «più simile» usa lo stesso giorno e lo stesso titolare da sostituire, poi sceglie il vicino più simile per volatilità e sensibilità ai fattori. Eguaglia o supera il residuo in tutti i panieri. In TR raggiunge il 68,57%, ma usa le date di cambio determinate dal segnale ed è un controllo diagnostico.</p>'
body+=details('Le sei combinazioni e il calo massimo',tab(['Strategia','USA','EU','TR'],[[name]+[pct(r.cagr)+' / '+pct(r.maxdd) for r in [ca[(ca.m==m)&(ca.arm==key)].iloc[0] for m in M]] for key,name in [('UNICA','UNICA'),('F7','F7 storico'),('R','Residuo'),('NEAR','Più simile'),('U50','Titolari al 50/50'),('R50','Residuo al 50/50')]])+'<p class="note">Ogni cella indica CAGR e massimo calo alle aperture. Il 50/50 qui parte nel 2024, mentre nella sezione 01 parte nel 2022. F7 storico mantiene le proprie difese. La colonna 2/3 della sezione 01 usa le difese di UNICA.</p>')
body+='</section><section id="stress">'+h2('03','Quanto reggono i guadagni?')
rows=[]
for m in M:
    r=V[V.m==m].set_index('sc')
    rows.append([m]+[ink(r.dcagr[k]) for k in ['base','cost','lag','joint']])
body+=tab(['Δ CAGR · pp','Base','Costi doppi','Ritardo','Congiunto'],rows)
body+='<p class="note">Scarto in punti percentuali fra residuo e UNICA. Base 15 punti base per lato più 1 per ordine, costo 30 punti base con ticket invariato, ritardo di un’apertura, congiunto con ulteriori 10 punti base sugli stop.</p>'
body+='<p><b>USA.</b> Le sostituzioni di marzo 2025 e luglio 2026 sono fra le più dannose. Anche eliminando la singola decisione peggiore il CAGR arriva solo al 65,93%, sotto il 67,57% di UNICA.</p><p><b>EU.</b> Il solo cambio da IBCJ.DE a EXV9.DE del 1º agosto 2025 spiega l’intero miglioramento.</p><p><b>TR.</b> Senza il cambio del 3 gennaio 2025 il CAGR cala al 62,87%, sotto il 65,43% di UNICA. Un’apertura di ritardo basta a invertire il vantaggio.</p>'
attr=read('attribution.csv')
body+=details('Le 23 decisioni, rimosse una alla volta',tab(['Paniere','Data','Uscente','Entrante','CAGR senza','Δ su UNICA · pp'],[[r.m,pd.Timestamp(r.date).strftime('%d/%m/%y'),r.old,r.new,pct(r.cagr_without),ink(r.without_vs_unica)] for r in attr.itertuples()])+'<p class="note">Ogni omissione ricalcola l’intero percorso. Gli effetti non si sommano. In due casi TR lo sfidante era già presente in portafoglio ed è stato ridimensionato.</p>')
body+='</section><section id="layer">'+h2('04','Le decisioni sui 15 layer')
body+='<p>Ogni voce distingue il ruolo del componente e la prova disponibile. ET173 ha misurato soprattutto graduatoria, sostituzione e pesi. Apri la voce per vedere anche il confronto storico ET130, che usa una metrica specifica per ogni layer.</p>'
for r in L.itertuples():
    g=E[E.layer==r.id];q=g.iloc[0];digits=6 if r.id=='L10' else 5 if r.id in ['L03','L04','L07'] else 3
    vals=[[t.paniere,num(t.numero,0),num(t.riferimento,digits),num(t.nuovo,digits)] for t in g.itertuples()]
    sub='<p>'+r.evidenza+'</p><p class="note"><b>Confronto storico ET130</b> · '+escape(q.metrica)+' · '+('più basso è meglio' if q.preferibile=='min' else 'più alto è meglio')+'. '+escape(q.rif)+' rispetto a '+escape(q.variante[0].lower()+q.variante[1:])+'.</p>'+tab(['Paniere','Casi','Riferimento','Variante'],vals)+'<div class="note">Unità del campione · '+escape(q.casi)+'. I valori locali non si sommano al CAGR.</div>'
    body+=details('<i>'+r.id+'</i>'+r.tema+'<span>'+r.decisione+'</span>',sub)
body+='</section><section id="metodo">'+h2('05','Decisione e limiti')
body+='<p><b>Resta UNICA.</b> Titolari F7, pesi orientati e rafforzamento selettivo. Restano attive la riserva, la gestione del profitto, la protezione sistemica, lo stop preattivato e il rientro SHOCK_DEPTH. E14 rimane candidata. Il criterio per ottimizzare insieme i layer non è stato raggiunto.</p>'
body+='<p><b>Prossima verifica.</b> Su nuovi piani P01, confrontare la probabilità di movimento estremo calibrata con ET90 a universo e segno fissi. Misurare separatamente previsione, decisioni diverse e risultato dopo i costi.</p>'
body+=details('Campione, metodo e limiti di verifica','<p>Abbinamenti nello stesso gruppo e alla stessa data, rapporto massimo 1,25 fra volatilità a 60 sedute, distanze massime 0,25 e 0,35 per i beta di mercato e di gruppo stimati su 120 sedute. Almeno 100 rendimenti validi su 120 e 50 su 60. Una linea per famiglia. I rendimenti richiedono scambi in tutte le 20 sedute.</p><p>Le bande simultanee al 95% usano 12.000 ricampionamenti a blocchi di sei mesi, con controlli a tre e dodici mesi. Famiglie separate per rango, conto e pesi. Gli intervalli economici riguardano scarti logaritmici annualizzati. Il CAGR impiega i giorni effettivi.</p><p>Per il test di selezione restano fissi i pesi giornalieri e le difese di piano dei titolari originali. Stop e rientri si applicano ai titoli sostitutivi. La riserva EU è ricostruita dai pesi archiviati. Le rettifiche storiche, i rendimenti totali e la negoziabilità all’apertura richiedono verifica indipendente. Paniere USA in USD, EU e TR in EUR. I panieri non sono tre repliche indipendenti.</p><p>Il modello del residuo usa 12 chiusure rettificate in più rispetto ai dati D2 di esecuzione. Il controllo cronologico riproduce le 55.088 previsioni con i soli dati antecedenti alla decisione nell’archivio. La data di prima pubblicazione esterna non è certificata. Una valutazione senza apertura fresca in EU e due in TR per UNICA e residuo nel periodo principale.</p>')
body+='</section><footer>Perseo · Ricerca su dati storici riutilizzati. Simulazioni al netto degli attriti modellati, prima delle imposte. Nessuna validazione prospettica e nessun ordine reale. <p><a href="https://github.com/AM1975MA/Test/blob/190e8c3fa0ff9652daceea2dc8983a28c1be4d1f/docs/perseo/esperimenti/2026-12-19_ET173ABCDE_v1.md">Protocollo A–E</a> · <a href="https://github.com/AM1975MA/Test/blob/639215075aa0269372b95efa5e16e989eff52ca5/docs/perseo/esperimenti/2026-12-19_ET173F_v1.md">Protocollo F</a> · <a href="https://github.com/AM1975MA/Test/tree/5c777744e1cacf71d037ae564c5fb8c783f54a70/research/perseo_20261124/et/et173/">Codice e risultati</a> · <a href="https://github.com/AM1975MA/Test/blob/6780e51ac35045037bd461ef4269eb9b26ef2db2/research/perseo_20261124/et/et130/README.md">ET130</a></p></footer></body></html>'
(D/'Perseo_ET173.html').write_text(body)
