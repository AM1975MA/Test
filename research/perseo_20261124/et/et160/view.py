from pathlib import Path
import pandas as pd
D=Path('et160')
def read(k):return pd.read_csv(D/(k+'.csv'),dtype={'model':str})
a=read('top');q=read('quality').query("window=='main'")
c=read('comparison').query('primary')
labels={'L':'Log mensile','5':'Prime 5','10':'Prime 10','15':'Prime 15','up':'Pesi crescenti','down':'Pesi decrescenti','half':'Seconda metà','A':'Area semplice','F':'Finale'}
def pct(x):return f'{100*x:.3f}'.replace('.',',')
s=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET160 · Integrale mensile</title>
<style>body{margin:3% auto;padding:0 3%;max-width:1130px;color:#143144;background:#f6fafb;font:16px/1.5 system-ui}h1{font-size:clamp(28px,4vw,48px);line-height:1.1}h2{border-top:2px solid #16877e;padding-top:.7em}p{max-width:88ch}div{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px;background:white;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;border-bottom:1px solid #e8eef1}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:inherit}thead{background:#16394e;color:white}tr{background:inherit}.base{background:#dce7ed;font-weight:bold}.plus{color:#006953;background:#e3f6ef}.minus{color:#8e391f;background:#fff0eb}a{color:#00695c;margin-right:20px}small{letter-spacing:.1em;color:#006953}@media print{body{font-size:12px}table{font-size:10px}th,td{padding:4px}section{break-inside:avoid}}</style>
<small>PERSEO / ET160 · 19 DICEMBRE 2026</small><h1>Quanto dura il vantaggio?</h1>
<p>33 mesi da gennaio 2024 a settembre 2026. Il modello logaritmico mensile di ET159 supera in media il controllo per volatilità dopo la quinta seduta. Gli intervalli di tutti e tre i mercati includono zero.</p>
<nav><a href="#USA">USA</a><a href="#EU">Europa</a><a href="#TR">Trade Republic</a></nav>
<h2>Confronto principale · Dopo la quinta chiusura</h2>
<p>Scarto medio del rendimento dal quinto giorno al rinnovo in punti percentuali rispetto all’intero paniere e a un paniere riponderato per fasce di volatilità. Intervalli simultanei sul secondo scarto, 5.000 ricampionamenti di tre mesi.</p>
<div><table><thead><tr><th>Paniere<th>Prima del controllo<th>Dopo il controllo<th>Intervallo 95% congiunto<th>Mesi favorevoli</tr></thead><tbody>''']
for r in c.itertuples():
 u=a[(a.m==r.m)&(a.model=='L')].iloc[0]
 s.append(f'<tr><td>{r.m}<td>{pct(u.late-u.late_all)}<td>{pct(r.delta)}<td>{pct(r.lo)} / {pct(r.hi)}<td>{r.wins} su 33</tr>')
s.append('''</tbody></table></div><h2>Le nove formulazioni</h2><p><b>Area</b> misura il rendimento medio delle chiusure rispetto al prezzo iniziale. <b>Finale</b> va da apertura a apertura. Entrambi sono espressi in percentuale per il 10% degli ETF con la previsione più alta. Gli scarti Δ sono punti percentuali rispetto al controllo per volatilità. <b>BA</b> è l’accuratezza bilanciata del segno dell’area in percentuale e <b>FP</b> conta i falsi positivi, entrambe le misure su tutti gli esiti validi.</p>''')
for m in ['USA','EU','TR']:
 s.append(f'<section><h2 id="{m}">{m}</h2><div><table><thead><tr><th>Obiettivo<th>Validi / scelti<th>Area<th>Finale<th>Δ area<th>Δ finale<th>Δ dopo 5<th>BA<th>FP</tr></thead><tbody>')
 for k,v in labels.items():
    u=a[(a.m==m)&(a.model==k)].iloc[0];r=q[(q.m==m)&(q.model==k)&(q.outcome=='A')].iloc[0]
    css='base' if k=='L' else ''
    s.append(f'<tr class="{css}"><td>{v}<td>{u.valid} / {u.n}<td>{pct(u.A)}<td>{pct(u.F)}')
    for j in ['A','F','late']:
        diff=u[j]-u[j+'_adj'];color='plus' if diff>0 else 'minus'
        s.append(f'<td class="{color}">{pct(diff)}')
    s.append(f'<td>{pct(r.BA)}<td>{r.FP}</tr>')
 s.append('</tbody></table></div></section>')
s.append('<p>Le prime 5, 10 e 15 sedute definiscono ciò che si cerca di prevedere prima dell’ingresso. La seconda metà mantiene come riferimento il prezzo di ingresso. I percorsi mancanti sono esclusi senza sostituzione. Storico già usato, risultati lordi e nessun cambiamento operativo.</p></html>')
Path('Perseo_ET160.html').write_text('\n'.join(s))
