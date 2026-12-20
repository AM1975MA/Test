"""Rapporto HTML offline. Cifre generate dalle misure e dai registri di replica."""
from infer import read,M,D
import numpy as np,pandas as pd
P=read('gains');L=read('local');C=read('contrast');I=read('f_intervals');O=read('omissions')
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
def performance(sc):
    rows=[]
    for m in M:
        p=P[P.m.eq(m)&P.sc.eq(sc)].set_index('arm')
        rows.append([m,'<b>'+pct(p.cagr.UNICA)+'</b>',pct(p.cagr.S),diff(100*p.vs_u.S),pct(p.dd.UNICA),pct(p.dd.S)])
    return table(['Area','UNICA','Nuova','Δ pp','DD U','DD S'],rows)
def chart(m):
    p=read('monthly');p=p[p.m==m].sort_values('month')
    z={k:100*np.exp(np.r_[0,np.cumsum(p[k].to_numpy())]) for k in ('UNICA','S','H22')}
    hi=np.ceil(max(max(v) for v in z.values())/20)*20
    lo=np.floor(min(min(v) for v in z.values())/20)*20
    colors=['#142e47','#b84130','#748b92']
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
            stamp='02/01/2024' if j==0 else 'Fine '+p.month.iloc[j-1]
            svg+=f'<circle cx="{x(j)}" cy="{y(a)}" r="3" fill="{c}" fill-opacity="0.05"><title>{stamp} · {k} · {n(a)}</title></circle>'
    svg+='</svg><div class="key">'+''.join(f'<span style="color:{c}">● {k} <b>{n(v[-1],1)}</b></span>' for (k,v),c in zip(z.items(),colors))+'</div>'
    return svg
def buckets():
    s='<div class="call">'
    for m in M:
        a=L[(L.m==m)&L.group.eq('main')].iloc[0]
        s+=f'<div class="row"><b>{m}</b><small>{int(a.n):,} esiti · {int(a.months)} mesi</small></div>'.replace(',','.')
        s+='<div class="stack">'+''.join(f'<span style="width:{v*100}%;background:{col}">{n(100*v,1)}%</span>' for v,col in zip([a.acc,a.neutral,a.rev],['#087363','#526981','#b23a2a']))+'</div>'
    return s+'<div class="key"><span style="color:#087363">● Accelera</span><span style="color:#526981">● Altro</span><span style="color:#b23a2a">● Inverte</span></div></div>'
def metrics():
    a=C[C.test=='binary'].set_index('m');b=C[C.test=='three'].set_index('m');d=C[C.test=='rev'].set_index('m')
    return table(['Area','V su T¹','S su V¹','V su T²','Inversione³'],[[m,diff(a.reduction_V_T[m]*100),diff(100*(1-a.S[m]/a.V[m])),diff(100*b.reduction_V_T[m],3),diff(d.reduction_V_T[m]*100)] for m in M])
def intervals():
    rows=[]
    for m in M:
        a=I[I.family.eq('V_T')&I.m.eq(m)&I.ref.eq('binary')].set_index('block')
        rows.append([m]+[n(1000*a.lo[k],2,True)+' a '+n(1000*a.hi[k],2,True) for k in [3,6,12]])
    return table(['Area','3 mesi','6 mesi','12 mesi'],rows)
def matched():
    b=read('match_summary').set_index('m')
    return table(['Area','Coppie','Δ accel.','Δ invers.','Δ ampiezza','Δ rend.'],[[m,int(b.scored[m])]+[n(b.loc[m,c]*100,2,True) for c in ['acc_diff','rev_diff','mag_diff','ret_diff']] for m in M])
def variants():
    names={'UNICA':'UNICA','F7':'F7','H22':'Rischio di coda ET174','E':'Riduci a ogni aumento¹','T':'Trend','V':'Trend e rapporto di volatilità','S':'Anche segno delle sedute','P':'Parità quando S segnala','B':'S con rafforzamento','G':'Accordo fra S e H22'}
    b=P[P.sc.eq('base')].pivot(index='arm',columns='m',values='cagr')
    return table(['Metodo']+M,[[label]+[pct(b.loc[k,m]) for m in M] for k,label in names.items()])
def omission(m):
    z=O[O.m==m].sort_values('date');p=read('pairs');raw=p[p.m.eq(m)].set_index('date')
    return table(['Piano','Favorito','Compagno','Giorni','Effetto¹'],[[t.date[5:7]+'/'+t.date[:4],t.fav+' '+pct(raw.loc[t.date,'ret_f']),t.mate+' '+pct(raw.loc[t.date,'ret_b']),int(t.days),diff(100*t.impact,3)] for t in z.itertuples()])
def hit():
    t=read('choices');t=t[t.arm.eq('S')].set_index('m')
    return table(['Area','Valutabili','UNICA','Regola S','Avvisi','Vince altro'],[[m,int(t.n[m]),pct(t.fav_rate[m]),pct(t.rule_rate[m]),int(t.plans[m]),int(t.valid[m]-t.fav_wins[m])] for m in M])
def freq():
    rows=[]
    for m in M:
        a=L[L.m.eq(m)].set_index('group')
        rows.append([m,pct(a.loc['main','up5']),pct(a.loc['main','up']),pct(a.loc['main','magnitude']),pct(a.loc['no_rise','magnitude']),pct(a.loc['strong','rev'])])
    return table(['Area','Sale a 5','Sale a fine','Ampiezza ↑','Ampiezza ≤','Inv. forte¹'],rows)
html=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET175 · Volatilità e direzione</title><style>{style}</style></head>
<body><main><header><div class="tag">Perseo ETF &nbsp; / &nbsp; ET175 A–F &nbsp; / &nbsp; 20 dicembre 2026</div>
<h1>Volatilità in aumento.<br>Quando il trend cambia verso?</h1>
<p class="lead">Il cambiamento della volatilità dà qualche informazione sulla direzione del singolo ETF. Il vantaggio si perde quando bisogna decidere quale dei due fondi sovrappesare.</p>
<div class="data"><div><b>6.591</b><span>episodi valutabili</span></div><div><b>14</b><span>riduzioni indicate</span></div><div><b>5 su 14</b><span>vittorie del compagno</span></div></div>
<div class="box"><b>Decisione di ricerca</b><br>Conservare i pesi di UNICA in tutti i panieri. Tenere il rapporto di volatilità come ipotesi predittiva, da verificare su dati nuovi.</div>
<nav><a href="#conto">CAGR</a><a href="#trend">Esiti</a><a href="#modelli">Modelli</a><a href="#scelte">Decisioni</a><a href="#solidita">Controlli</a></nav></header>
<section id="conto"><small>01 &nbsp; / &nbsp; Confronto economico</small><h2>La nuova regola riduce il CAGR nei tre panieri</h2>
<p>Se il favorito è in rialzo con volatilità crescente e il modello S preferisce il compagno, si dimezza lo scarto dalla parità. Un 75/25 diventa 62,5/37,5. Si mantengono gli ETF, le riserve e le difese di UNICA.</p>
{select('sc',['Base','Costo','Ritardo','Congiunto'],[performance(k) for k in ['base','cost','lag','joint']])}
<p class="note">CAGR simulato dal 2 gennaio 2024 al 2 novembre 2026, dopo i costi e prima delle imposte. Δ in punti percentuali annui su UNICA, calcolato prima degli arrotondamenti. DD indica il calo massimo alle aperture per UNICA e S. Base di 15 punti base per lato più 1 per ordine. Costo a 30 punti base per lato. Ritardo di un’apertura. Congiunto con entrambi gli stress e altri 10 punti base sugli stop.</p>
<h3>Andamento di 100 unità iniziali</h3>
{select('mk',M,[chart(m) for m in M])}
<p class="note">Valori mensili, scenario base. H22 è la regola di rischio di ET174. Il calo massimo si misura sulle aperture giornaliere. In USA migliora di 1,05 punti con S, a fronte di 1,56 punti di CAGR in meno.</p>
<details><summary>Dieci configurazioni a confronto</summary>{variants()}<p class="note">¹ Il confronto E richiede trend positivo, volatilità in aumento sul favorito e dati disponibili per entrambi. Le varianti diverse da S hanno finalità diagnostica. Alcune danno gli stessi pesi in tutte le date.</p></details></section>
<section id="trend"><small>02 &nbsp; / &nbsp; Definizioni e campione</small><h2>Tre esiti possibili dopo un rialzo</h2>
<p>Si confronta la volatilità degli ultimi 10 rendimenti giornalieri con quella dei 40 precedenti. Il trend è positivo quando l’ETF è salito nelle 20 sedute appena concluse. Si osserva poi il rendimento fra l’apertura del piano e quella del piano mensile successivo.</p>
{buckets()}
<p><b>Accelera</b> se il ritmo giornaliero logaritmico supera quello delle precedenti 20 sedute. <b>Inverte</b> se il rendimento futuro è negativo. <b>Altro</b> comprende rialzi meno rapidi, ritmo invariato e rendimento nullo.</p>
<p class="note">Ogni mese ha lo stesso peso. Il numero di osservazioni per mese varia ampiamente. Le percentuali rappresentano medie di quote mensili e possono differire dai rapporti fra i conteggi cumulati.</p>
<details><summary>Ampiezza e direzione a cinque sedute e a fine piano</summary>{freq()}<p class="note">Le prime due colonne misurano la quota in guadagno fra le aperture del piano e quelle a cinque sedute o al successivo piano mensile. Ampiezza indica la media del valore assoluto dei rendimenti, con volatilità in aumento (↑) e stabile o in diminuzione (≤). ¹ Frequenza di inversione con volatilità cresciuta di almeno il 25%.</p></details>
<h3>Confronto fra ETF con velocità e rischio iniziali simili</h3>
{matched()}
<p class="note">Differenze in punti percentuali fra ETF con volatilità crescente e fondo di controllo dello stesso mese e paniere. Campioni appaiati per tendenza normalizzata e volatilità precedente. 4.042 confronti validi. Un controllo può ricorrere più volte, fino a 32 in un singolo mese TR.</p>
<p>In Europa, sui 32 mesi disponibili gli ETF con volatilità crescente accelerano più spesso di 8,73 punti. Anche le inversioni sono più frequenti di 3,81 punti. Lo scarto medio di rendimento è −0,10 punti. La frequenza di accelerazione dipende dai mesi inclusi e dalla lunghezza dei blocchi di ricampionamento.</p>
</section>
<section id="modelli"><small>03 &nbsp; / &nbsp; Capacità predittiva</small><h2>Quanto aggiungono le sedute positive e negative?</h2>
<p><b>T</b> misura trend e volatilità precedente. <b>V</b> aggiunge il rapporto fra volatilità recente e precedente. <b>S</b> aggiunge lo squilibrio fra i quadrati dei rendimenti giornalieri positivi e negativi e la sua interazione con il trend.</p>
<p><b>Riduzione percentuale dell’errore di Brier.</b> I valori positivi indicano un miglioramento. I confronti V su T sono approfondimenti decisi dopo il primo risultato.</p>
{metrics()}
<p class="note">¹ Separazione condizionata tra accelerazione e inversione. Sono esclusi i 1.798 esiti intermedi. ² Confronto su tutte le tre classi. ³ Confronto V su T per l’inversione contro tutti gli altri esiti.</p>
<div class="box"><b>Il risultato più stabile riguarda Trade Republic.</b> L’errore condizionato di V scende del 2,47% rispetto a T. Il miglioramento persiste nei tre segmenti annuali e con blocchi di 3, 6 e 12 mesi. Quando si includono i rallentamenti, l’errore sulla sola inversione aumenta dello 0,45%.</div>
<p>La distinzione tra giornate positive e negative cambia la preferenza di V una sola volta su 102 piani, il 1° dicembre 2025 in Europa. Nessuno dei confronti primari di S ha una banda simultanea interamente favorevole.</p>
<details><summary>Intervalli per il vantaggio condizionato di V su T</summary>{intervals()}<p class="note">Differenza di Brier T meno V, moltiplicata per 1.000, sui 32 mesi comuni. Bande simultanee al 95% per nove confronti esplorativi. Se l’intervallo comprende zero, i dati non stabiliscono il segno del vantaggio.</p></details></section>
<section id="scelte"><small>04 &nbsp; / &nbsp; Dalla previsione al peso</small><h2>Un ETF in perdita può ancora essere il migliore della coppia</h2>
<p>Il favorito originario ha perso terreno in sette dei quattordici segnali. In tre di questi sette casi il compagno ha perso ancora di più. Altre cinque volte il favorito ha rallentato senza invertire, due volte ha accelerato.</p>
<div class="call"><small>USA &nbsp; / &nbsp; 2 giugno 2026</small><h3>XSD −3,15% &nbsp; · &nbsp; DBO −20,96%</h3><p>Il segnale avrebbe ridotto XSD a favore di DBO. Nel mese XSD ha preceduto DBO di 17,81 punti. Togliendo questa sola modifica il divario di CAGR fra la strategia e UNICA si restringe da −1,56 a −0,07 punti.</p></div>
{hit()}
<p class="note">Quota di vincitori indicati sui piani completi. La regola S indica l’altro ETF in caso di conflitto ma riduce solo il sovrappeso sul conto. In TR, il 3 febbraio 2026, uno slot è rimasto inattivo fino al successivo rinnovo. Sono quindi 13 le modifiche effettive su 14 avvisi.</p>
<details><summary>Riesame dei singoli interventi</summary>{select('ev',M,[omission(m) for m in M])}<p class="note">Le colonne dei due ETF riportano i rendimenti fra le aperture P01. Giorni indica sedute con variazione effettiva dei pesi obiettivo. ¹ Differenza in punti di CAGR fra S e lo stesso conto rieseguito senza la singola decisione. Gli effetti non si sommano.</p></details>
<h3>Il massimo USA dipende da due interventi su PALL</h3>
<p>Agire solo quando S e H22 concordano porterebbe gli USA dal 67,57% al 68,86% di CAGR. Sono tre interventi. Senza quello del 4 novembre 2024 lo scarto scende da +1,29 a −0,26 punti. Senza entrambi gli interventi sulla coppia PALL/XLK scende a −1,08. La regola non è mai intervenuta in EU o TR.</p></section>
<section id="solidita"><small>05 &nbsp; / &nbsp; Affidabilità</small><h2>Che cosa resta da verificare</h2>
<p>Una domanda utile per la prossima prova è se, prima di togliere peso al favorito, si possa identificare un vantaggio <b>relativo</b> del compagno dopo i costi. Va verificata su nuovi piani, registrando entrambe le previsioni prima dell’apertura. La calibrazione L03 di ET174 rimane separata.</p>
<details><summary>Campione, cronologia e controlli</summary><ul>
<li>55.088 ETF-piano nel periodo 2024–ottobre 2026. Storia di prezzo e volume sufficiente per 35.468, esito anche osservabile per 34.076. L’aumento della volatilità con trend positivo interessa 6.755 casi, dei quali 6.591 valutabili. Soltanto 33 sono titolari F7. La copertura più bassa riguarda TR.</li>
<li>36 aggiornamenti trimestrali, stima dal 2022 con soli esiti già maturi. Per quattro origini EU la chiusura più recente e la data informativa di UNICA non coincidono. Si usa il dato locale disponibile entro la data informativa. In ottobre 2026 USA e TR hanno una valorizzazione patrimoniale, ma manca il rinnovo P01 completo.</li>
<li>120 percorsi comprensivi dei controlli e delle regole con pesi coincidenti. 24 repliche dei controlli Q, 14 omissioni di S. Ricalcolo per giorno e per coppia della variante G. Verificate cassa e commissioni. Le etichette mensili del motore sono state riconciliate con gli interventi effettivi. I valori economici sono invariati.</li>
<li>12.000 ricampionamenti circolari sincronizzati sui mesi comuni. Intervalli simultanei per famiglia, con blocchi di 6 mesi e controlli a 3 e 12. Restano aperti la copertura dei rendimenti totali, la disponibilità originale dei dati e il rischio di selezione dovuto ai numerosi test sullo stesso storico.</li></ul></details></section>
<footer>Perseo ETF · Ricerca storica, nessun ordine reale. <a href="https://github.com/AM1975MA/Test/blob/24be866d6b3483a19d546ae1804268a2eaabd988/docs/perseo/esperimenti/2026-12-20_ET175ABCDE_v1.md">Piano A–E</a> · <a href="https://github.com/AM1975MA/Test/blob/324e07d3e1cb38b8de47901f00db82881ca41d8a/docs/perseo/esperimenti/2026-12-20_ET175F_v1.md">Approfondimento F</a> · <a href="https://public.econ.duke.edu/~ap172/Patton_Sheppard_REStat_2015.pdf">Patton e Sheppard, 2015</a>. Quest’ultimo studio riguarda la persistenza della volatilità su dati ad alta frequenza. Qui si prova una misura giornaliera su ETF e un diverso obiettivo direzionale.</footer>
</main></body></html>"""
(D/'Perseo_ET175.html').write_text(html,encoding='utf-8')
