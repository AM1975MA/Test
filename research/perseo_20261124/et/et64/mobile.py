"""Generate a self-contained, mobile-first report with offline controls."""
from shared import *
from html import escape
def fmt(x,n=2,sign=False):
    return format(x,('+' if sign else '')+'.'+str(n)+'f').replace('.',',').replace('-','−')
def pct(x):return fmt(100*x)+'%'
def row(*cells):
    return '<tr>'+''.join('<td>'+str(c)+'</td>' for c in cells)+'</tr>'
def table(cols,body):
    return '<table><thead><tr>'+''.join('<th>'+c+'</th>' for c in cols.split('|'))+'</tr></thead><tbody>'+body+'</tbody></table>'
def chart(m):
    t=get('monthly').query('market==@m and month>="2022-01" and scenario=="base"').pivot(index='month',columns='rule',values='logret')
    y=(t.STABILE-t.E14).cumsum().values
    y=100*np.expm1(np.r_[0,y])
    lo=5*np.floor(min(y)/5);hi=5*np.ceil(max(y)/5)
    X=lambda i:40+302*i/58
    Y=lambda v:14+138*(hi-v)/(hi-lo)
    bits=['<svg viewBox="0 0 354 180" role="img" aria-label="Scarto percentuale cumulato di STABILE rispetto a E14, dati mensili">']
    for v in np.unique([lo,0,hi]):
        bits.append(f'<path d="M40 {Y(v)}H342" stroke="{("#819394" if v==0 else "#dae4e3")}"/><text x="34" y="{Y(v)+4}" text-anchor="end">{fmt(v,0)}%</text>')
    for i in [0,12,24,36,48]:
        bits.append(f'<text x="{X(i)}" y="171" text-anchor="middle">{2022+i//12}</text>')
    points=' '.join(f'{X(i):.2f},{Y(v):.2f}' for i,v in enumerate(y))
    bits.append(f'<polyline points="{points}" stroke="#bb4b2f" fill="none" stroke-width="2.4" stroke-linejoin="round"/><circle cx="342" cy="{Y(y[-1])}" r="3.5" fill="#bb4b2f"/></svg>')
    return ''.join(bits),fmt(y[-1],1,True)+'%'
css="""
*{box-sizing:border-box}body{margin:0;color:#142f36;background:#f2f4ef;font:16px/1.53 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{width:min(100%,850px);padding:0 18px 34px;margin:auto}header{background:#12333c;color:#fff;padding:27px 24px;margin:0 -18px 22px}
header p{max-width:620px;color:#d9ece8;margin-bottom:0}h1{font:normal clamp(31px,6vw,48px)/1.08 Georgia,serif;letter-spacing:-.02em;margin:19px 0}
h2{font:normal 27px/1.2 Georgia,serif;margin:26px 0 8px}h3{font-size:16px;margin:0 0 8px}
.tag{color:#99dbce;font-size:12px;font-weight:700;letter-spacing:.11em}p{margin:8px 0 14px}small,.small,footer{font-size:13px;color:#4a6369}
table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.35}td,th{padding:9px 5px;text-align:right;border-bottom:1px solid #dfe6e2}
th{font-size:12px;color:#4e666a}td:first-child,th:first-child{text-align:left;padding-left:0}td:last-child,th:last-child{padding-right:0}
article,details{padding:16px;background:white;border-radius:12px;margin:14px 0}article p:last-child{margin-bottom:0}
.neg{color:#a03920;font-weight:700}.accent{color:#0a665c;font-weight:700}.call{border-left:4px solid #0b7269;padding-left:14px;margin:20px 0}
input{position:absolute;opacity:0}label{cursor:pointer;display:inline-block;text-align:center;padding:11px 0;width:32.5%;background:#dde7e3;font-weight:700;border-radius:8px;font-size:14px}
input:checked+label{background:#0b665e;color:#fff}input:focus-visible+label{outline:3px solid orange}
section{display:none}#USA:checked~.USA,#EU:checked~.EU,#TR:checked~.TR{display:block}
svg{display:block;width:100%;max-width:580px;margin:0 auto}text{font-size:10px;fill:#415b60}
summary{font-size:15px;cursor:pointer;font-weight:700}details[open] summary{margin-bottom:10px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,315px),1fr));gap:0 12px}.grid article{margin:6px 0}
.badge{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:#527071;font-weight:700}
.lg{display:block;font:normal 32px/1.15 Georgia,serif;color:#a03920;margin-bottom:10px}
a{color:#086a65}footer{margin-top:24px;border-top:1px solid #c6d3d1;padding-top:12px}
@media(max-width:420px){main{padding:0 12px 24px}header{margin:0 -12px 20px;padding:23px 16px}article,details{padding:12px}table{font-size:13px}th{font-size:11.5px}label{font-size:13px}td,th{padding:8px 2px}}
@media print{section{display:block!important}input,label{display:none}article,details{break-inside:avoid}header{background:#fff;color:#12333c}header p,.tag{color:#12333c}}
"""
HTML="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · Quanto vale scegliere il favorito?</title><style>"""+css+"""</style><main>
<header><div class="tag">PERSEO &nbsp; / &nbsp; ET64–66 &nbsp; · &nbsp; 16 DIC 2026</div>
<h1>Quanto vale scegliere<br>il favorito?</h1>
<p>La continuità a 21 sedute cambia 5 pronostici su 174. Solo uno è corretto. La regola che aumenta il peso al 75% quando la previsione è stabile rende meno di E14 in tutti e tre i panieri.</p></header>
<h2>Il risultato sul conto</h2>
<p class="small">Crescita annua composta simulata da gennaio 2022 a ottobre 2026. Costi di negoziazione inclusi, imposte escluse. Lo scarto è in punti percentuali rispetto a E14.</p>"""
A=get('accounts').query('year==2022')
title={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
body=''
for m in M:
    t=A.query("market==@m and scenario=='base'").set_index('rule')
    body+=row(title[m] if m!='TR' else 'TR',pct(t.cagr.PARI),pct(t.cagr.E14),pct(t.cagr.STABILE),'<span class="neg">'+fmt(100*(t.cagr.STABILE-t.cagr.E14),2,True)+'</span>')
HTML+=table('Paniere|50/50|E14|Stabile|Scarto',body)
HTML+='<p class="call"><b>Esito della prova</b><br>Regola respinta. UNICA resta invariata ed E14 rimane candidata. Nessuno dei 27 confronti principali esclude lo zero con blocchi di sei mesi.</p><h2>Esplora i tre panieri</h2>'
for m in M:
    HTML+=f'<input type="radio" name="basket" id="{m}" '+('checked' if m=='TR' else '')+f'><label for="{m}">{title[m]}</label>'
insight={
'USA':'Il modello diretto indovina 27 mesi su 58. Scegliere sempre il favorito iniziale ne indovina 36. Il vantaggio di STABILE sul 50/50 sparisce senza i tre mesi più favorevoli.',
'EU':'Il 60,3% di scelte corrette sembra incoraggiante. REL indica però il favorito 55 volte su 58. Sui 30 mesi più rigorosi indovina 14 volte. STABILE interviene una sola volta.',
'TR':'In tutte le 32 decisioni attive STABILE punta sul secondo ETF. Questo vince nel 62,5% dei mesi attivi e nel 53,8% degli altri mesi. Sul campione più rigoroso la regola ne indovina 9 su 18.'}
for m in M:
    s=get('scores').query("market==@m and sample=='main'").set_index('model')
    c=A.query("market==@m and scenario=='base'").set_index('rule')
    p=get('monkeys').query("market==@m and sample=='main'").set_index('rule')
    h=p.loc['STABILE']
    svg,total=chart(m)
    HTML+=f'<section class="{m}"><h2>{title[m]}</h2><p>{insight[m]}</p>'
    HTML+=f'<div class="grid"><article><div class="badge">Capitale finale rispetto a E14</div><b class="lg">{total}</b>{svg}<p class="small">Ogni punto confronta il capitale delle due strategie a parità di valore iniziale. Zero indica parità. È uno scarto cumulato, diverso dal CAGR.</p></article>'
    HTML+='<article><h3>Previsioni prima dei costi</h3>'
    HTML+=table('Modello|Corrette|Brier ↓|AUC ↑',''.join(row(k,str(round(v.acc*58))+'/58',fmt(v.brier,4),fmt(v.auc,3)) for k,v in s.iterrows()))
    HTML+=f'<p class="small">BASE usa i dati di prezzo e i pesi iniziali. REL aggiunge la frequenza relativa di vittorie giornaliere. REG considera anche il regime di volatilità. Con una probabilità fissa del 50% il Brier è 0,25. Una AUC di 0,5 indica discriminazione casuale.</p><p><b>{int(h.correct)} su {int(h.active)}</b> scelte attive corrette con STABILE.</p></article></div>'
    HTML+=f'<article><h3>Confronto con 1.000 scelte casuali ripetute</h3>'
    HTML+=table('Regola|Mesi attivi|Rendimento|Accuratezza',''.join(row(k.capitalize(),int(p.active[k]),int(p.at_least_return[k]),int(p.at_least_hits[k])) for k in ['FAVORITO','DIRETTO','MARGINE','STABILE']))
    HTML+='<p class="small">Numero di sequenze che eguagliano o superano la regola sul rendimento medio lordo o sul numero di pronostici corretti. Un valore basso favorisce il modello. Il sorteggio sceglie la direzione negli stessi mesi attivi, con gli stessi pesi e mantenendo il 50/50 nelle astensioni.</p></article>'
    HTML+='<details><summary>Rendimenti, cali e ordini simulati</summary>'+table('Regola|CAGR|Calo max|Ordini',''.join(row(k,pct(v.cagr),pct(v.mdd),int(v.orders)) for k,v in c.iterrows()))+'<p class="small">PARI applica il 50/50 fino al primo cambio di coppia o ruolo, come STABILE. CONTINUO mantiene il 50/50 anche dopo il cambio. STAB_E14 usa E14 in caso di astensione.</p></details>'
    z=get('contrasts').query("market==@m")
    HTML+='<details><summary>Costi raddoppiati e ritardo di una seduta</summary>'+table('Controllo|Base|Costi|Ritardo|Insieme',''.join(row(k.control,*[fmt(x,2,True) for x in [k.base,k.cost,k.lag,k.joint]]) for k in z.itertuples()))+'<p class="small">Scarto di CAGR di STABILE in punti. Lo scenario congiunto aggiunge anche 10 punti base di slittamento sugli stop.</p></details>'
    z=get('directions').merge(get('labels')).merge(get('application')).query('market==@m').sort_values('mi')
    HTML+='<details><summary>Le 58 decisioni mensili</summary><p class="small">P(A) indica la probabilità assegnata al favorito iniziale. Il peso di A precede le difese. Il differenziale A−B è il risultato lordo a fine piano in punti. L’asterisco segnala un cambio di coppia o ruolo nel mese.</p>'
    HTML+=table('Mese|P(A)|Peso A|A−B',''.join(row(k.month+('*' if k.reset else ''),fmt(k.p*100,1)+'%',fmt(k.weight_A*100,0)+'%',fmt(k.gap,2,True)) for k in z.itertuples()))+'</details></section>'
HTML+="""
<h2>Dove si perde il vantaggio su TR</h2>
<p>In nove mesi attivi la coppia o l’ordine dei titolari cambia prima della fine del piano. In questi mesi il modello indovina otto volte il vincitore finale. Il conto, però, è già tornato a E14 al momento del cambio.</p>
<article><h3>Contributi al divario sul 50/50</h3>
"""+table('Mesi|Corrette|Coppia fissa|Conto',row('Con cambio','8/9','+4,69','−0,20')+row('Senza cambio','12/23','−0,80','−0,20')+row('Neutri','—','0,00','−0,03')+row('Totale','20/32','+3,89','−0,42'))+"""
<p class="small">Punti di crescita logaritmica annua, arrotondati. La coppia fissa esclude protezioni, sostituzioni e costi. Il conto li comprende. I sottogruppi sono osservabili a posteriori.</p></article>
<p><b>3 gennaio 2024.</b> Il secondo ETF viene favorito al 75%. Il giorno dopo cambia il piano. Mantenere i nomi fino al 2 febbraio avrebbe aggiunto 9,09 punti lordi rispetto al 50/50 in quel mese. Nel conto quel vantaggio non si realizza.</p>
<h2>Come leggere la prova</h2>
<p>Il test mantiene fermi i due ETF iniziali. Per passare da 50/50 a 75/25 servono concordanza tra probabilità e margine, un margine superiore a 0,60 punti e conferma in almeno il 75% delle 500 ristime. Stabilità e probabilità di vincere sono misure diverse.</p>
<p>Il prossimo controllo utile è stimare quanto vale cambiare i pesi fino alla prima sostituzione o inversione dei ruoli, includendo i costi e le protezioni effettive. Il momento di quel cambio va osservato solo dopo la previsione.</p>
<footer>Ricerca retrospettiva su 58 mesi per paniere, con storico dal 2020 e ultima apertura il 2 novembre 2026. Due esiti EU del 2020 esclusi. Le simulazioni condividono lo storico. Il campione è stato esaminato più volte e non consente una conferma prospettica. Nessun ordine reale. <a href="https://github.com/AM1975MA/Test/tree/cf04dab3c43e7a59404232431139375e7898e794/research/perseo_20261124/et/et64">Dati, codice e verifiche</a>.</footer></main></html>"""
(H/'Perseo_ET64-66.html').write_text(HTML)
