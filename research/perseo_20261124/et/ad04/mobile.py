"""Generate a private, offline reader from the saved simulation tables."""
from base04 import *
from html import escape
import sys
def num(x,d=2):return f'{x:.{d}f}'.replace('.',',').replace('-','−')
def pct(x):return num(100*x)+'%'
def pp(x):return ('+' if x>0 else '')+num(100*x)+' pp'
def table(cols,rows):
    return '<table><thead><tr>'+''.join(f'<th>{v}</th>' for v in cols)+'</tr></thead><tbody>'+''.join(
        '<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
def title(n,text):return f'<div class="kicker">{n}</div><h2>{text}</h2>'
def color(x):return 'good' if x>=0 else 'bad'
def stat(x,s):return f'<div><strong>{x}</strong>{s}</div>'
def detail(r):
    if not r.eligible:return 'late','Già sotto la soglia'
    if r.Solo_first==5:return 'open','Perdita alla sesta apertura'
    if r.event:return ('hit','Perdita anticipata') if r.Live else ('miss','Perdita mancata')
    if r.Live:return 'false','Falso allarme'
    return 'quiet','Nessun allarme o perdita oltre il 5%'
head="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Perseo · Rischio del favorito</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f4ef;color:#122f40;font:16px/1.48 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header{background:#102e3a;color:white}header>div,main{max-width:890px;margin:auto;padding:20px}header>div{padding-block:30px}
h1{font:500 clamp(31px,5.1vw,48px)/1.07 Georgia,serif;letter-spacing:-.02em;margin:8px 0 15px}
h2{font-size:21px;line-height:1.2;margin:5px 0 13px}p{margin:10px 0}header p{max-width:720px;color:#dfecef}
.kicker{font-size:12px;font-weight:720;letter-spacing:.11em;text-transform:uppercase;color:#256a60}header .kicker{color:#9ee3d6}
nav{display:flex;gap:6px;position:sticky;top:0;padding:10px 0;z-index:3;background:#f5f4ef}button,nav a{font:inherit;cursor:pointer}
nav a{border:1px solid #bfccc9;background:white;border-radius:8px;font-weight:680;flex:1;text-align:center;padding:10px;text-decoration:none}
nav a[aria-current=true]{color:white;background:#154c50}a{color:#135b54}
section{padding:20px;border-radius:11px;background:white;border:1px solid #dfe4df;margin:0 0 16px}
article{scroll-margin-top:70px}article[hidden]{display:none}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0}
.stats div{background:#e8f4ef;padding:12px;border-radius:7px;line-height:1.3;font-size:14px}.stats strong{font-size:23px;display:block;margin-bottom:3px}
.note,footer{font-size:14px;color:#4b606a}.info{background:#f6f0e2;border-left:3px solid #bf742f;padding:12px;margin:12px 0 5px}
table{width:100%;border-collapse:collapse;font-size:15px;margin-top:8px}td,th{padding:8px 4px;border-bottom:1px solid #e8ebe7;text-align:right}th{font-size:13px;color:#4b606a}td:first-child,th:first-child{text-align:left}
tbody tr:first-child{background:#edf5f2;font-weight:680}.good{color:#00634f}.bad{color:#a44021}
.calendar{display:grid;grid-template-columns:38px repeat(12,1fr);gap:4px;align-items:center;margin-top:15px;text-align:center;font-size:13px}
.calendar button,.sw{border:0;border-radius:4px;min-width:0;font-size:13px;font-weight:750;padding:8px 0}
.calendar button[aria-pressed=true]{outline:2px solid #072c42;outline-offset:1px}
.quiet{color:#4a625d;background:#ecf0ee}.late{color:white;background:#526776}.open{color:white;background:#69478e}.hit{color:white;background:#007565}
.miss{color:white;background:#a53723}.false{color:#643404;background:#ffd694}
.legend{display:flex;flex-wrap:wrap;gap:6px 12px;margin-block:14px;font-size:13px}.sw{display:inline-block;text-align:center;width:22px;padding:3px 0}
aside{background:#f5f7f5;border:1px solid #dce5df;border-radius:7px;padding:14px;min-height:180px}
aside p{font-size:14px;overflow-wrap:anywhere;margin:6px 0}footer{padding-bottom:30px}
@media(max-width:550px){main{padding:7px 10px}header>div{padding:24px 16px}nav a{padding:9px 2px;font-size:15px}section{padding:14px 12px}body{font-size:15px}
td,th{padding:7px 3px;font-size:13px}.stats div{padding:9px 6px;font-size:12px}.stats strong{font-size:21px}.calendar{gap:3px;grid-template-columns:31px repeat(12,1fr);font-size:11px}.calendar button{font-size:11px;padding:9px 0}.stats{gap:5px}}
</style>
<header><div><div class="kicker">Perseo · AD04 &nbsp; / &nbsp; 16 dicembre 2026</div>
<h1>Quando il favorito rischia di perdere il 5%</h1>
<p>Negli USA le prime cinque aperture aiutano a riconoscere il rischio. Ridurre l'esposizione a ogni allarme costa più di quanto fa risparmiare in tutti e tre i panieri.</p>
<div class="kicker">58 piani per mercato &nbsp; · &nbsp; gen 2022 – ott 2026</div></div></header>
<main><nav><a href="#USA">USA</a><a href="#EU">Europa</a><a href="#TR">TR</a></nav>
<section><div class="kicker">I 42 episodi dei tre panieri</div>
<h2>Quanto tempo resta per intervenire?</h2>
<div class="stats"><div><strong>11</strong>già avvenuti alla quinta apertura</div><div><strong>3</strong>alla sesta apertura, prima degli ordini</div><div><strong>28</strong>successivi alla possibile riduzione</div></div>
<p>Il modello ha anticipato <b>15 dei 28</b> episodi successivi. Altri 25 avvisi sono stati falsi e uno coincide con una perdita già maturata all'apertura di intervento.</p>
<p class="note">Una perdita è un calo oltre il 5% dal saldo iniziale del piano, misurato alle aperture sul conto simulato con il solo favorito. Le protezioni storiche restano attive. I periodi possono coincidere fra mercati.</p></section>"""
names={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
comments={'USA':'Il miglioramento predittivo resta positivo anche togliendo i tre mesi più favorevoli. Cinque falsi allarmi su cinque hanno ridotto il saldo del piano.',
          'EU':'La soglia di un terzo manca tutti i dieci episodi residui. Usare il solo saldo alla quinta apertura dà un errore leggermente inferiore a quello del modello completo.',
          'TR':'Un allarme corretto coincide con la perdita già maturata alla sesta apertura. Il guadagno di precisione rispetto al solo saldo rimane incerto.'}
out=head
A=get('early_joined');S=get('early_scores');B=get('alerts');H=get('early_overview')
accounts=pd.concat([get('accounts'),get('early_accounts')]).query('year==2022 and scenario=="base"')
sym={'hit':'✓','miss':'!','false':'F','quiet':'·','late':'5','open':'6'}
for m in M:
    h=H[H.market==m].iloc[0];s=S[S.market==m].set_index('rule')
    p=s.loc['Live'];b=B[B.market==m].set_index('rule')
    f=A[A.market==m].sort_values('month')
    out+=f'<article id="{m}"><section>'+title(names[m]+' · 01','La previsione dopo cinque aperture')
    out+='<div class="stats">'+stat(f'{h.hits_later}/{h.later}','perdite anticipate')+stat(int(p.false_positive),'falsi allarmi')+stat(num(p.auc,3),'AUC')+'</div>'
    out+=f'<p>Su {h.evaluated} piani ancora esposti al rischio, il modello ha segnalato {h.hits} delle {h.residual} perdite residue. Di queste, {h.hits_later} sono avvenute dopo la sesta apertura.</p>'
    out+=table(['Previsione','Brier','AUC','Avvisi'],[[label,num(s.loc[r,'brier'],4),num(s.loc[r,'auc'],3),int(s.loc[r,'alerts'])] for r,label in [('Live','Completa'),('Distance','Solo saldo'),('Start','Volatilità'),('Freq','Frequenza')]])
    out+='<p class="note">Il modello completo usa volatilità iniziale, saldo e minimo dopo cinque aperture. Brier più basso indica un errore minore. L’AUC misura quanto bene il modello ordina il rischio. Una graduatoria casuale vale in media 0,5.</p><div class="info">'+comments[m]+'</div></section>'
    out+='<section>'+title(names[m]+' · 02','Le decisioni mese per mese')+'<p class="note">Seleziona un mese per confrontare l’avviso con la perdita effettiva e il costo della riduzione.</p>'
    out+='<div class="calendar"><b></b>'+''.join('<b>'+i+'</b>' for i in 'GFMAMGLASOND')
    items=[]
    for j,r in enumerate(f.itertuples()):
        k,desc=detail(r)
        if j%12==0:out+='<b>'+r.month[:4]+'</b>'
        out+=f'<button type="button" class="{k}" data-idx="{j}" aria-label="{r.month} {desc}" aria-pressed="false">{sym[k]}</button>'
        info=f'<b>{r.month} · {desc}</b><p>Favorito {escape(r.fav)} · Secondo {escape(r.other)}</p>'
        if r.eligible:
            info+=f'<p>Rischio stimato il {r.observed} <b>{pct(r.Live_p)}</b>. '+('Allarme' if r.Live else 'Nessun allarme')+f' per il {r.act}.</p>'
        else:info+='<p>Perdita già osservata alla quinta apertura. Il modello non interviene.</p>'
        info+=f'<p>Saldo alla quinta apertura {pct(r.current)}. Minimo nell’intero piano di Solo {pct(-r.Solo_depth)}. Saldo a fine piano di Solo {pct(r.Solo_return)}.</p>'
        if r.Live:
            info+=f'<p>Riducendo di un terzo la quota del favorito in E14, il saldo del piano varia di <b class="{color(r.delta)}">{pp(r.delta)}</b> e il minimo di <b>{pp(r.floor)}</b>.</p>'
        items.append(info)
    out+='</div><div class="legend">'+''.join(f'<span><b class="sw {k}">{sym[k]}</b> {v}</span>' for k,v in [('hit','anticipata'),('false','falso avviso'),('miss','mancata'),('late','già avvenuta'),('open','alla sesta apertura'),('quiet','nessun evento')])+'</div>'
    out+='<aside aria-live="polite">Seleziona una casella.</aside>'+''.join('<template>'+z+'</template>' for z in items)+'</section>'
    out+='<section>'+title(names[m]+' · 03','Quanto costa proteggersi?')
    q=accounts[accounts.market==m].set_index('rule')
    out+=table(['Conto','CAGR','Calo max','Ordini'],[[label,pct(q.loc[r,'cagr']),pct(q.loc[r,'mdd']),q.loc[r,'orders']] for r,label in [('E14','E14'),('Live','Dopo 5 aperture'),('Risk','A inizio piano'),('Rel','Rischio relativo'),('Half','Soglia −2,5%'),('UNICA','UNICA')]])
    out+=f'<p>Rispetto a E14, dopo cinque aperture il CAGR cambia di <b>{pp(q.loc["Live","cagr"]-q.loc["E14","cagr"])}</b>. Il massimo calo dal picco passa da {pct(q.loc["E14","mdd"])} a {pct(q.loc["Live","mdd"])}.</p>'
    out+='<p class="note">Ogni conto evolve separatamente. Le differenze del calendario isolano la singola decisione a saldo iniziale comune. I risultati annui includono 15 punti base per lato e 1 unità monetaria per ordine, prima delle imposte.</p></section>'
    out+='<section>'+title(names[m]+' · 04','Il limite della previsione iniziale')
    out+=table(['Regola','Avvisi','Corretti','Falsi'],[[label,int(b.loc[r,'alarms']),int(b.loc[r,'tp']),int(b.loc[r,'fp'])] for r,label in [('Risk','Rischio iniziale'),('Vol','Volatilità'),('Rel','Rischio relativo'),('RelVol','Volatilità relativa')]])
    out+=f'<p class="note">Qui tutte le {h.breaches} perdite sono ancora possibili. Il modello di inizio piano genera un avviso da una probabilità di un terzo. La versione relativa usa la posizione rispetto ai precedenti dello stesso mercato, con soglia al 75° percentile.</p></section></article>'
out+="""
<footer><b>Solo ricerca storica</b><p>UNICA resta il riferimento ed E14 la candidata. L’analisi dopo cinque aperture è nata dalla lettura del risultato mensile. Non ci sono dati futuri di conferma. Nessun ordine reale.</p>
<a href="https://github.com/AM1975MA/Test/tree/a3721cf8de92d04a90e4f467f0163d919724a065/research/perseo_20261124/et/ad04">Previsioni e simulazioni su Test</a></footer>
</main><script>
const articles=[...document.querySelectorAll('article')],tabs=[...document.querySelectorAll('nav a')];
function show(m){articles.forEach(a=>a.hidden=a.id!==m);tabs.forEach(t=>t.setAttribute('aria-current',String(t.hash==='#'+m)))}
tabs.forEach(t=>t.onclick=e=>{e.preventDefault();show(t.hash.slice(1));document.querySelector('nav').scrollIntoView()});
articles.forEach(a=>{
 const cells=[...a.querySelectorAll('button')],cards=[...a.querySelectorAll('template')];
 cells.forEach(b=>b.onclick=()=>{cells.forEach(c=>c.setAttribute('aria-pressed',String(c===b)));a.querySelector('aside').replaceChildren(cards[Number(b.dataset.idx)].content.cloneNode(true))});
 (a.querySelector('button.hit')||a.querySelector('button.false')||cells[0]).click()
});
show('USA');
</script></html>"""
Path(sys.argv[1]).write_text(out)
