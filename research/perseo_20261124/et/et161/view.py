from pathlib import Path
import pandas as pd
D=Path('et161')
def read(k):return pd.read_csv(D/(k+'.csv'))
q=read('quality');a=q[q.scope=='common'];c=read('curve');s=read('segments');ci=read('intervals')
colors={'USA':'#11689c','EU':'#b35b13','TR':'#00816e'}
def n(v,d=2):return f'{100*v:.{d}f}'.replace('.',',')
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET161 · Durata del segnale</title>
<style>body{margin:3% auto;padding:0 3%;max-width:1080px;color:#143144;background:#f6fafb;font:16px/1.5 system-ui}h1{font-size:clamp(28px,4vw,48px);line-height:1.1}h2{border-top:2px solid #16877e;padding-top:.7em}p{max-width:88ch}div{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px;background:white;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;border-bottom:1px solid #e8eef1}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:inherit}thead{background:#16394e;color:white}tr{background:inherit}.base{background:#dce7ed;font-weight:bold}a{color:#00695c;margin-right:20px}small{letter-spacing:.1em;color:#006953}svg{width:100%;min-width:560px;background:white}text{fill:#344e62;font-size:14px}@media print{body{font-size:12px}table{font-size:10px}th,td{padding:4px}section{break-inside:avoid}}</style>
<small>PERSEO / ET161 · 19 DICEMBRE 2026</small><h1>Quanto dura il segnale a cinque sedute?</h1>
<p>Da gennaio 2024 a settembre 2026 si osservano 658.855 percorsi completi a 20 sedute. Negli USA il vantaggio medio del decimo superiore si accumula nelle prime tre settimane. Il profilo cambia in Europa e TR. I confronti principali restano incerti.</p>
<nav><a href="#USA">USA</a><a href="#EU">Europa</a><a href="#TR">Trade Republic</a></nav>
<h2>Una previsione iniziale, venti chiusure</h2>
<p>Rendimento cumulato dall’apertura meno quello del paniere con distribuzione simile della volatilità, in punti percentuali. Si mantiene il 10% degli ETF con la previsione più alta, senza sostituire i percorsi mancanti. Ogni data d’ingresso ha lo stesso peso.</p>
<div><svg viewBox="0 0 920 365" role="img" aria-label="Scarto cumulato del decimo superiore rispetto al controllo di volatilità">''']
def X(j):return 75+j*38
def Y(v):return 222-500*v
for v in [-.2,-.1,0,.1,.2,.3,.4]:
 color='#5f7788' if v==0 else '#e2eaef'
 out.append(f'<path d="M75 {Y(v)} H835" stroke="{color}"/><text x="60" y="{Y(v)+5}" text-anchor="end">{n(v/100,1)}</text>')
for d in [0,5,10,15,20]:
 out.append(f'<text x="{X(d)}" y="350" text-anchor="middle">{d}</text>')
for m,color in colors.items():
 b=c[c.m==m]
 pts=' '.join(f'{X(j)},{Y(100*v)}' for j,v in enumerate([0]+list(b.cumulative)))
 out.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="3" fill="none"/><text x="846" y="{Y(100*b.cumulative.iloc[-1])+4}" style="fill:{color};font-weight:bold">{m}</text>')
 for r in b.itertuples():out.append(f'<circle cx="{X(r.day)}" cy="{Y(100*r.cumulative)}" r="3" fill="{color}"><title>{m} · seduta {r.day} · {n(r.cumulative,3)} pp</title></circle>')
out.append('''</svg></div><h2>Rendimento aggiuntivo per periodo</h2>
<p>Ogni colonna copre cinque sedute distinte. L'intervallo riguarda le sedute 6–10, con correzione per i sei test principali. La media dei rendimenti dei singoli periodi non si somma esattamente al rendimento composto.</p>
<div><table><thead><tr><th>Paniere<th>1–5<th>6–10<th>11–15<th>16–20<th>Intervallo 6–10 (pp)</tr></thead><tbody>''')
for m in colors:
 b=ci[(ci.m==m)&(ci.model==5)].set_index('metric')
 out.append(f'<tr><td>{m}'+''.join('<td>'+n(b.loc['block'+str(j),'delta'],3) for j in range(1,5))+f'<td>{n(b.loc["block2","lo"],3)} / {n(b.loc["block2","hi"],3)}</tr>')
out.append('''</tbody></table></div><h2>Otto orizzonti di previsione</h2><p>Ogni riga usa il proprio modello. Il segno è quello della media dei log rapporti fra chiusure e apertura iniziale. BA è l’accuratezza bilanciata su tutti i percorsi comuni. FP indica gli allarmi di rialzo errati, FN i rialzi mancati. La correlazione è la media giornaliera fra previsioni e integrali realizzati. Le ultime due colonne riportano gli scarti del 10% superiore rispetto al controllo per volatilità in punti percentuali. La prima usa le cinque sedute successive all’orizzonte con percorso valido a 25 giorni, la seconda le prime venti dall’ingresso. La riga mensile cambia solo la frequenza delle osservazioni usate per addestrare il modello.</p>''')
for m in colors:
 out.append(f'<section><h2 id="{m}">{m}</h2><div><table><thead><tr><th>Sedute<th>BA %<th>FP<th>FN<th>Correlazione<th>5 successive<th>Fino a 20</tr></thead><tbody>')
 for k in [1,2,3,5,7,10,15,20,0]:
    r=a[(a.m==m)&(a.model==k)].iloc[0];b=s[(s.m==m)&(s.model==k)].set_index('segment')
    label=k or '5 · mensile';css='base' if k==5 else ''
    out.append(f'<tr class="{css}"><td>{label}<td>{n(r.BA)}<td>{r.fp}<td>{r.fn}<td>{n(r.IC/100,4)}<td>{n(b.loc["next5_common","adj"],3)}<td>{n(b.loc["to20","adj"],3)}</tr>')
 out.append('</tbody></table></div></section>')
out.append('<p>Le origini giornaliere si sovrappongono. Bootstrap temporale di 42 sedute, 5.000 repliche. Dati storici già esaminati. I rendimenti sono lordi. Nessuna modifica operativa.</p></html>')
Path('Perseo_ET161.html').write_text('\n'.join(out))
