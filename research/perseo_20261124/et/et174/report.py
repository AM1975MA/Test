"""Genera un rapporto HTML consultabile senza rete. Nessun dato di prezzo."""
import numpy as np,pandas as pd
from html import escape
from pathlib import Path
from infer import read,M,D
P=read('gains');F=read('f_gains');L=read('local');B=read('bands')
r=read('monthly').merge(read('f_monthly'),on=['m','month'])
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
def main(sc):
    rows=[]
    for m in M:
        a=P[(P.sc==sc)&(P.m==m)].set_index('arm');b=F[(F.sc==sc)&(F.m==m)].set_index('arm')
        rows.append([m,'<b>'+pct(a.cagr.UNICA)+'</b>',pct(a.cagr.H22),diff(a.vs_u.H22*100),pct(b.cagr.M2),diff(b.vs_u.M2*100)])
    return table(['Area','UNICA','Rischio','Δ pp','Saldo','Δ pp'],rows)
def chart(m):
    sub=r[r.m==m];data={k:100*np.exp(np.r_[0,np.cumsum(sub[k].values)]) for k in ('U','H','log_M2')}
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
        s+='<polyline stroke-linejoin="round" fill="none" stroke="'+color+'" stroke-width="2.6" points="'+' '.join(f'{x(i):.2f},{y(v):.2f}' for i,v in enumerate(vals))+'"/>'
        for i,v in enumerate(vals):
            stamp='02/01/2024' if i==0 else 'Fine '+sub.month.iloc[i-1]
            s+=f'<circle cx="{x(i)}" cy="{y(v)}" r="3" fill="{color}" fill-opacity="0.05"><title>{stamp} · {n(v)}</title></circle>'
    s+='</svg>'
    s+='<div class="key">'+''.join(f'<span style="color:{col}">● {label} <b>{n(v[-1],1)}</b></span>' for label,col,v in zip(['UNICA','Rischio','Saldo'],colors,data.values()))+'</div>'
    u=read('accounts');w=read('f_accounts');a=pd.concat([u[(u.m==m)&u.arm.isin(['UNICA','H22','F7'])&u.sc.eq('base')],w[(w.m==m)&w.arm.eq('M2')&w.sc.eq('base')]]).set_index('arm')
    s+=table(['Metodo','CAGR','Calo max','Ordini','Stop','Esp. media'],[[v,pct(a.cagr[k]),pct(a.maxdd[k]),int(a.orders[k]),int(a.stops[k]),pct(a.exposure[k])] for k,v in zip(['UNICA','H22','M2','F7'],['UNICA','Rischio','Saldo','F7'])])
    return s
def layers():
    rows=[]
    for m in M:
        z=L[L.m==m].set_index(['task','group']);a=z.loc['A','all'];b=z.loc['B','all'];h=z.loc['A','F7']
        rows.append([m,f'{int(a.n):,}'.replace(',','.'),diff(100*(1-a.new/a.raw)),diff(100*(1-a.new/a.old)),diff(100*(1-h.new/h.old)),diff(100*(1-b.new/b.old))])
    return table(['Paniere','Esiti','L03 / ET90','L03 / ET130','L03 titolari¹','L05 / ET130'],rows)
def bands():
    rows=[]
    for m in M:
        s=B[(B.m==m)&B.block.eq(6)&B.ref.eq('ET130')].set_index('family').loc['A']
        row=L[(L.task=='A')&L.group.eq('all')&L.m.eq(m)].iloc[0]
        rows.append([m,n(row.raw,6),n(row.old,6),n(row.new,6),n(1000*s.lo,3,True)+' a '+n(1000*s.hi,3,True)])
    return table(['Paniere','ET90','ET130','Continuo','Vantaggio × 1.000'],rows)
def winner():
    z=read('choice_effects');w=read('f_local')
    rows=[]
    for m in M:
        v=z[z.m.eq(m)&z.version.eq('v22')].iloc[0];u=w[w.m.eq(m)&w.v.eq('M2')].iloc[0]
        rows.append([m,int(v.plans),str(int(v.fav_wins))+' / '+str(int(v.scored)),pct(u.fav),pct(v.hit),pct(u.sat)])
    return table(['Paniere','Riduzioni','Vince favorito¹','UNICA','Rischio','Saldo'],rows)
def alternate():
    rows=[]
    for k,t in [('F7','F7'),('UNICA','UNICA'),('HALL','Dimezza sempre'),('H00','Rischio grezzo'),('H11','Rischio ET130'),('H22','Rischio nuovo'),('P22','Parità nel conflitto'),('I22','Inversione nel conflitto'),('M0','Saldo grezzo'),('M1','Saldo ET130'),('M2','Saldo nuovo'),('INV2','Inversione sul saldo')]:
        u=P if k in set(P.arm) else F
        a=u[u.sc.eq('base')&u.arm.eq(k)].set_index('m')
        rows.append([t]+[pct(a.cagr[m]) for m in M])
    return table(['Metodo','USA','EU','TR'],rows)
style="""*{box-sizing:border-box}body{margin:0;background:#f2f4f4;color:#142e47;font:16px/1.53 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-variant-numeric:tabular-nums}main{max-width:920px;margin:auto;background:white;padding:35px 52px 44px}header{border-top:5px solid #11766d;padding:18px 0 4px}small,.tag{font-weight:700;letter-spacing:.11em;font-size:12px;color:#07695e;text-transform:uppercase}h1{font-size:clamp(31px,5vw,47px);line-height:1.04;letter-spacing:-.043em;margin:19px 0}h2{font-size:24px;line-height:1.18;letter-spacing:-.025em;margin:8px 0 13px}h3{font-size:18px;margin:17px 0 6px}p{margin:9px 0 15px}.lead{font-size:19px;color:#2d4859}.note,footer{font-size:14px;color:#536879}.box{padding:14px 18px;background:#edf6f3;border-left:4px solid #107368;margin:17px 0}.box b,.up{color:#006f5b}.up,.dn{font-weight:650}.dn{color:#a73524}section{border-top:1px solid #dae1e2;padding:25px 0 18px}nav{display:flex;flex-wrap:wrap;gap:14px;margin:14px 0 18px}a{color:#04665d;text-underline-offset:3px}nav a{font-size:14px}.scroll{overflow-x:auto;margin:15px 0}table{border-collapse:collapse;font-size:15px;width:100%;white-space:nowrap}th,td{text-align:right;padding:10px 8px;border-bottom:1px solid #e6eaed}th{background:#edf1f3;color:#344f60;font-size:13px}td:first-child,th:first-child{text-align:left;font-weight:bold}tbody tr:hover{background:#f4f8f6}.pane{display:none}.pick{margin-top:14px}.pick input{position:absolute;opacity:0;width:1px;height:1px}.pick label{display:inline-block;background:#eaf0f1;padding:7px 14px;margin:0 6px 6px 0;border-radius:20px;cursor:pointer;font-size:14px;font-weight:650}.pick input:checked+label{background:#173651;color:white}.pick input:focus-visible+label{outline:2px solid #138c7a;outline-offset:2px}.key{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;font-size:14px}svg{width:100%;max-height:336px;display:block;margin:10px auto 0}svg text{font:12px Arial;fill:#536879}circle:hover{fill-opacity:1;r:5}summary{cursor:pointer;color:#04665d;font-weight:650;padding:9px 0}details{margin-top:8px}footer{border-top:2px solid #dfe7ea;padding-top:12px}ul{padding-left:22px}li{margin:7px 0}@media(max-width:650px){main{padding:18px 15px}h2{font-size:22px}header .tag{font-size:11px}.lead{font-size:17px}table{font-size:13px}td,th{padding:9px 6px}th{font-size:12px}.pick label{font-size:13px;padding:7px 10px}.note,.key{font-size:13px}.key{gap:9px}nav{gap:10px}.scroll{border-right:1px solid #e7ecec}td:first-child,th:first-child{position:sticky;left:0;background:#f4f7f8}}@media(max-width:520px){#conto .pane table{font-size:clamp(10px,3.2vw,14px)}#conto .pane th,#conto .pane td{padding:9px 3px}#conto .pane th{font-size:11px}}@media print{body{background:white}main{padding:0}nav,.pick input,.pick label{display:none}.pane{break-inside:avoid}section{break-inside:auto}h2{break-after:avoid}.scroll,details{break-inside:avoid}body,table{font-size:12px}}"""
html=f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo ET174 · Calibrazione e pesi</title><style>{style}</style></head>
<body><main><header><div class="tag">Perseo ETF &nbsp; / &nbsp; ET174 A–F &nbsp; / &nbsp; 20 dicembre 2026</div>
<h1>La probabilità migliora.<br>Il favorito resta quello di UNICA.</h1>
<p class="lead">La nuova calibrazione stima meglio la probabilità che un ETF si allontani dalla mediana. Usarla per ridurre il peso del favorito avrebbe sacrificato troppi rialzi.</p>
<div class="box"><b>Decisione di ricerca</b><br>Conservare coppia, pesi e difese di UNICA. Portare alla verifica su date nuove soltanto la calibrazione continua di L03. Nessun cambio operativo.</div>
<nav><a href="#conto">CAGR</a><a href="#nav">Patrimonio</a><a href="#previsioni">Previsioni</a><a href="#scelte">Favorito</a><a href="#prove">Verifiche</a></nav></header>
<section id="conto"><small>01 &nbsp; / &nbsp; Risultato economico</small><h2>Quanto costa dimezzare il sovrappeso</h2>
<p>Da 75/25 a 62,5/37,5, oppure da 66,7/33,3 a 58,3/41,7. La coppia rimane la stessa. Il peso di ciascun titolo cambia solo quando entrambi sono attivi.</p>
{select('sc',['Base','Costi doppi¹','Ritardo','Congiunto'],[main(k) for k in ['base','cost','lag','joint']])}
<p class="note">CAGR simulato dal 2 gennaio 2024 al 2 novembre 2026 dopo attriti, prima delle imposte. Δ in punti percentuali (pp) annui su UNICA, calcolato prima degli arrotondamenti. ¹ La componente proporzionale passa da 15 a 30 punti base per lato. Resta 1 unità fissa per ordine. Ritardo di un’apertura. Congiunto con entrambi gli stress e altri 10 punti base sugli stop.</p>
<p><b>Rischio · H22.</b> Si riduce il peso quando il danno atteso dalla coda negativa del favorito supera quello del compagno di oltre 0,30 punti percentuali. Succede 41 volte su 102.</p>
<p><b>Saldo · M2.</b> Si riduce il peso se il rendimento relativo atteso del compagno è più alto di oltre 0,30 punti, considerando anche rialzi e movimenti centrali. La seconda prova, definita dopo la prima, interviene 10 volte.</p>
<details><summary>Confronta anche parità, inversione e modelli precedenti</summary>{alternate()}<p class="note">Varianti diagnostiche. Selezionare a posteriori il risultato più alto di ogni colonna userebbe informazioni successive alle decisioni. I codici dei modelli e gli altri incroci sono nell’archivio.</p></details></section>
<section id="nav"><small>02 &nbsp; / &nbsp; Percorso del capitale</small><h2>Crescita di 100 unità iniziali</h2>
<p class="note">Scenario base con osservazioni mensili. Il calo massimo in tabella usa tutte le aperture giornaliere. Le scale dei grafici cambiano per paniere.</p>
{select('mk',M,[chart(m) for m in M])}
<p><b>Il risultato europeo dipende dal 1° luglio 2024.</b> Quel giorno il peso obiettivo di EXV3.DE sarebbe sceso dal 75% al 62,5% a favore di EXSA.DE. Togliendo quell’intervento e rieseguendo il motore, lo scarto di CAGR passa da +0,34 a −0,04 punti.</p>
<p><b>Il costo maggiore negli USA.</b> Il 5 gennaio 2026 la regola riduce GLD a favore di VB. Togliendo quella scelta lo svantaggio scende da 8,63 a 4,83 punti annui. Il problema rimane anche senza quell’episodio.</p></section>
<section id="previsioni"><small>03 &nbsp; / &nbsp; L03 e L05</small><h2>Quale errore si riduce davvero</h2>
<p>Un estremo è uno scarto di almeno 5 punti percentuali in una delle due direzioni rispetto alla mediana dei rappresentanti. L03 stima la probabilità di quell’evento. L05 ne stima la dimensione quando lo scarto è negativo. Un ETF può guadagnare in termini assoluti e restare indietro di 5 punti.</p>
<p><b>Riduzione percentuale dell’errore.</b> I numeri positivi indicano un miglioramento. I confronti sono appaiati per mese. Ogni mese pesa allo stesso modo.</p>{layers()}
<p class="note">L03 usa il Brier, ossia l’errore quadratico medio della probabilità. L05 usa l’errore quadratico in punti percentuali al quadrato sui soli 2.152 casi di coda negativa. ¹ Soli titolari F7 rispetto a ET130, 66 / 68 / 66 esiti.</p>
<p><b>L03 supera il criterio locale.</b> La calibrazione continua riduce l’errore su tutti e tre gli universi anche togliendo i tre mesi più favorevoli. Sui soli titolari USA l’errore aumenta dello 0,46% rispetto a ET130. Rispetto alla correzione per fasce, solo Trade Republic ha un intervallo simultaneo interamente positivo con tutti i blocchi provati.</p>
<p><b>L05 resta inconclusiva.</b> La combinazione tra scala di volatilità e media storica perde il vantaggio negli USA e in Europa togliendo i tre mesi migliori. Su Trade Republic peggiora già prima di questa esclusione.</p>
<details><summary>Vedi i Brier e l’incertezza della differenza</summary>{bands()}<p class="note">Brier più basso è migliore. Ultima colonna riferita a ET130 meno continuo, per mille, intervallo simultaneo al 95% su 33 mesi comuni, blocchi di sei mesi. Per EU i valori puntuali comprendono il 34° mese, disponibile solo in quel paniere.</p></details></section>
<section id="scelte"><small>04 &nbsp; / &nbsp; L12</small><h2>Il favorito vince in 26 conflitti su 39</h2>
<p>La regola basata sul solo rischio avrebbe spesso ridotto la posizione sul vincitore. La scelta del vincitore e il rendimento sul conto sono misure separate.</p>
{winner()}<p class="note">¹ Vittorie del favorito originario fra i soli conflitti valutabili. Le ultime tre colonne misurano la quota di vincitori indicati sui piani completi, scegliendo in via diagnostica il compagno in caso di conflitto. Le strategie H22 e M2 si limitano a dimezzare il sovrappeso. I conflitti valutabili simultaneamente nei tre mercati coprono due soli mesi.</p>
<ul><li>Con la regola di rischio, aggiornare i due modelli cambia soltanto 5 scelte rispetto a ET130. A probabilità continua, cambiare la sola stima L05 lascia invariati tutti i 102 piani.</li><li>Con la regola di saldo, la calibrazione continua cambia due scelte su 102 rispetto alla versione per fasce, entrambe europee. L’errore sul differenziale fra i due ETF aumenta in tutti i panieri.</li></ul></section>
<section id="prove"><small>05 &nbsp; / &nbsp; Solidità e limiti</small><h2>Perché mantenere i pesi attuali</h2>
<p>Nessuna delle due regole principali raggiunge +0,50 punti di CAGR in ciascun paniere. Tutte le bande principali sul vantaggio economico rispetto a UNICA includono zero. In Europa anche l’esclusione dei tre migliori mesi differenziali di H22 porta il vantaggio sotto zero.</p>
<details><summary>Campione, motore e controlli di replica</summary>
<p>102 piani in 34 mesi. Su 55.088 previsioni, 1.651 appartengono a due piani senza esito mensile completo, ottobre 2026 negli USA e in TR. Altre 1.167 mancano di prezzi o volumi validi agli estremi. Restano 52.270 esiti. Il conto ha comunque la valorizzazione del 2 novembre per tutti. Nove piani intermedi TR riportano ai pesi di controllo, quattro abbreviano interventi H22.</p>
<p>Il motore D2 eredita lo stato dal 2020. Nell’UE si recuperano le riserve datate del controllo. Nello scenario base, da gennaio 2024, il motore segnala 0 / 1 / 2 aperture con quotazioni non aggiornate in USA / EU / TR per UNICA e H22. Nessun ordine bloccato nello stesso intervallo. Restano da verificare la disponibilità originaria dei dati e la copertura dei rendimenti totali.</p>
<p>Verificate 174 impronte ET130 e 24 controlli mercato–strategia–scenario, per 41.616 righe giornaliere e 12.670 eseguiti. Riesaminati 336 percorsi, inclusi controlli ripetuti e pesi coincidenti, più 51 omissioni singole. Bande simultanee per famiglia di confronti con 12.000 ricampionamenti circolari sincronizzati, blocchi di 3, 6 e 12 mesi. Nessuna correzione copre l’intero storico delle ricerche Perseo.</p></details>
<p class="box"><b>Prossima verifica</b><br>Registrare prima dell’apertura, su nuovi piani P01, le probabilità ET90, ET130 e continue con il segno invariato. Valutarle sia sull’universo sia sui due titolari. Il pacchetto contiene la procedura. Nessuna raccolta avviata.</p></section>
<footer>Perseo ETF · Prova storica di sviluppo su dati già esaminati. I rendimenti simulati non sono una previsione. <a href="https://github.com/AM1975MA/Test/blob/f13081ff6cca58596f5ebdf777412686f39e0aff/docs/perseo/esperimenti/2026-12-20_ET174ABCDE_v1.md">Piano A–E</a> · <a href="https://github.com/AM1975MA/Test/blob/bf874aef35b5e0f747c2fb7ef05cf506f79d41ef/docs/perseo/esperimenti/2026-12-20_ET174F_v1.md">Estensione F</a></footer>
</main></body></html>"""
(D/'Perseo_ET174.html').write_text(html,encoding='utf-8')
