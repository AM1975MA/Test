import pandas as pd
from pathlib import Path
D=Path('et159')
def get(n):return pd.read_csv(D/(n+'.csv'))
t=get('top').merge(get('quality').query("window=='main'"),how='left',on=['m','model'])
q=get('comparison').query('primary')
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ET159 · Area mensile</title>
<style>body{margin:3% auto;padding:0 3%;max-width:1070px;color:#153045;background:#f6fafb;font:16px/1.5 system-ui}h1{font-size:clamp(28px,4vw,48px);line-height:1.1}h2{border-top:2px solid #169080;padding-top:1em}p{max-width:84ch}div{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px;background:white;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px 10px;border-bottom:1px solid #e8eef1}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:inherit}thead{background:#16394e;color:white}tr{background:inherit}.base{background:#dce7ed;font-weight:bold}.plus{color:#006953;background:#e3f6ef}.minus{color:#8e391f;background:#fff0eb}a{color:#00695c;margin-right:20px}small{letter-spacing:.1em;color:#006953}@media print{body{font-size:12px}table{font-size:10px}th,td{padding:4px}section{break-inside:avoid}}</style>
<small>PERSEO / ET159 &nbsp; · &nbsp; 19 DICEMBRE 2026</small><h1>Il percorso e il rendimento finale</h1>
<p>33 mesi da gennaio 2024 a settembre 2026. Per ciascun modello si osserva il 10% degli ETF con la previsione più alta. La riga del paniere comprende tutti gli ETF valutabili. Le ultime due colonne misurano il segno sull'intero campione valido.</p>
<nav><a href="#USA">USA</a><a href="#EU">Europa</a><a href="#TR">Trade Republic</a><a href="#test">Incertezza</a></nav>
<p><b>Area</b> è il rendimento medio delle chiusure rispetto al prezzo iniziale. <b>Scarto</b> indica la differenza di area in punti percentuali rispetto all’intero paniere. <b>Finale</b> misura il rendimento al rinnovo. <b>Dopo 5</b> parte dalla quinta chiusura. <b>BA</b> è la media delle percentuali di riconoscimento dei due segni. <b>FP</b> conta le previsioni positive con area nulla o negativa.</p>''']
names=dict(R='Ridge',H='Boosting',E='Extra Trees')
labels=dict(A='area',F='finale',L='log',D='parti separate',G='regolarità')
def fmt(x):return f'{100*x:.2f}'.replace('.',',')
for m in ['USA','EU','TR']:
 u=t[t.m==m].set_index('model')
 out.append(f'<section><h2 id="{m}">{m}</h2><div><table><thead><tr><th>Modello · obiettivo<th>Validi / scelti<th>Area %<th>Scarto pp<th>Finale %<th>Dopo 5 %<th>BA area %<th>FP area</tr></thead><tbody>')
 for k in ['all']+[s+j for s in names for j in labels]:
    r=u.loc[k];d=r.A-u.loc['all','A'];base=k=='all'
    name='Paniere' if base else names[k[0]]+' · '+labels[k[1]]
    css='base' if base else '';color='' if base else ('plus' if d>0 else 'minus')
    out.append(f'<tr class="{css}"><td>{name}<td>{r.observed} / {r.chosen}<td>{fmt(r.A)}<td class="{color}">{fmt(d)}<td>{fmt(r.F)}<td>{fmt(r.late)}')
    out.append('<td>—<td>—</tr>' if base else f'<td>{fmt(r.BA_A)}<td>{int(r.FP)}</tr>')
 out.append('</tbody></table></div></section>')
out.append('<section><h2 id="test">Area semplice contro obiettivo finale</h2><p>Differenza dell’area realizzata nei rispettivi decimi superiori, in punti percentuali. Intervalli con correzione Bonferroni sui nove confronti al 95% complessivo. I mesi favorevoli sono quelli in cui il modello addestrato sull’area supera quello addestrato sul rendimento finale.</p><div><table><thead><tr><th>Paniere · modello<th>Differenza<th>Limite inferiore<th>Limite superiore<th>Mesi favorevoli</tr></thead><tbody>')
for r in q.itertuples():
 out.append(f'<tr><td>{r.m} · {names[r.model[0]]}<td>{fmt(r.delta)}<td>{fmt(r.lo)}<td>{fmt(r.hi)}<td>{r.wins} / 33</tr>')
out.append('</tbody></table></div></section><p>Le altre varianti sono esplorative. Storico già utilizzato, percorsi incompleti esclusi senza sostituzione. Misure lorde, senza simulazione del conto. Per metodi e limiti consultare il rapporto ET159.</p></html>')
Path('Perseo_ET159.html').write_text('\n'.join(out))
