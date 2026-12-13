"""Generate a standalone, keyboard-friendly report directly from anonymized tables."""
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import date

def tab(name,ext=''):
    return pd.read_csv(Path('results')/(name+'.csv'+ext),float_precision='round_trip')
def num(x,signed=True,d=2):
    if abs(x)<.5*10**(-d):x=0.
    return format(x,('+' if signed else '')+'.'+str(d)+'f').replace('.',',').replace('-','−')
def pct(x):
    return num(x*100,False)+'%'
def when(d):return date.fromisoformat(d).strftime('%d/%m/%Y')
def relative_chart(m):
    frame=tab('mesi','.xz').query('market==@m and scenario=="base"').pivot(index='month',columns='arm',values='log')
    series=np.r_[0.,100*np.expm1((frame.Insieme-frame.UNICA).cumsum())]
    assert len(series)==59
    low=min(np.floor(series.min()),-1)
    high=max(np.ceil(series.max()),1)
    def x(i):return 67+i*556/58
    def y(v):return 20+156*(high-v)/(high-low)
    lines=[]
    for val in [high,0,low]:
        lines.append(f'<path d="M67 {y(val)}H623" stroke="#98abb4" stroke-width="{1 if val else 2}"/><text x="60" y="{y(val)+5}" text-anchor="end">{num(val,False,0)}%</text>')
    for i in range(0,58,12):
        lines.append(f'<text x="{x(i):.1f}" y="202">{2022+i//12}</text>')
    points=' '.join(f'{x(i):.2f},{y(v):.2f}' for i,v in enumerate(series))
    return f"""<svg viewBox="0 0 640 215" role="img" aria-label="Patrimonio relativo a UNICA, da gennaio 2022 a novembre 2026. Differenza finale {num(series[-1])} per cento.">
    {''.join(lines)}<polyline points="{points}" stroke="#007068" stroke-width="3.5" fill="none" stroke-linejoin="round"/><circle cx="{x(58)}" cy="{y(series[-1])}" r="5" fill="#007068"/></svg>
    <p class="meta">Scarto finale di patrimonio su UNICA <b>{num(series[-1])}%</b>. Ogni punto confronta i saldi alla prima apertura del mese. Sotto lo zero la variante ha meno capitale.</p>"""

def render():
    accounts=tab('metriche').query('scenario=="base" and period=="main"').set_index(['market','arm'])
    compare=tab('confronti').query('ref=="UNICA"').set_index(['market','arm'])
    omitted=tab('omissioni').query('arm=="Insieme"')
    w=tab('piani').merge(omitted[['market','date','contribution','delta_without','stronger']],on=['market','date'],validate='1:1')
    valid=tab('finestre','.xz').query('version=="base"')[['market','date','valid','r_UNICA','r_Insieme']]
    w=w.merge(valid,on=['market','date'],validate='1:1')
    outcomes=tab('finestre_sintesi').query('version=="base" and sample=="own" and arm=="Insieme" and selection=="changed"').set_index('market')
    sections=[]
    for m,title,comment in [
        ('USA','USA','Il 5 gennaio 2026 la riduzione del sovrappeso cambia la successiva esposizione di febbraio. Anche escludendo questa scelta, il CAGR resta sotto UNICA.'),
        ('EU','Europa','La combinazione migliora crescita e calo massimo. Sulla crescita, la sola stabilità ottiene di più, con un calo massimo leggermente peggiore di UNICA.'),
        ('TR','Trade Republic','La verifica con 64 sedute complete cambia il segno del confronto. Le rettifiche dei prezzi di esecuzione portano la regola principale a −0,40 punti di CAGR rispetto a UNICA.')]:
        d=w[w.market==m].sort_values('date')
        a=compare.loc[m,'Insieme']
        sample=outcomes.loc[m]
        rows=[]
        for arm,label in [('UNICA','UNICA'),('Vol','Volatilità'),('Stabilita','Stabilità'),('Insieme','Insieme'),('Insieme5','Insieme a 5 punti'),('Complete','Solo dati completi')]:
            e=accounts.loc[m,arm]
            rows.append(f'<tr class="{"bold" if arm=="Insieme" else ""}"><td>{label}</td><td>{pct(e.cagr)}</td><td>{pct(-e.maxdd)}</td><td>{pct(e.vol)}</td></tr>')
        block=f"""<section id="{m}"><h2>{title}</h2><p>{comment}</p><div class="summary">
        <div><small>Piani modificati</small><b>{len(d)}</b></div><div><small>Δ CAGR</small><b>{num(a.delta*100)} pp</b></div><div><small>Calo evitato</small><b>{num(a.delta_maxdd*100)} pp</b></div></div>
        <table><thead><tr><th>Regola</th><th>CAGR</th><th>Calo max</th><th>Vol. annua</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
        <h3>Prima dei costi e delle difese</h3>
        <p>Fra i {int(sample.n)} piani modificati con dati di esito completi, la coppia ha reso di più in <b>{int(sample.better)}</b> casi e ha subito un calo massimo minore in <b>{int(sample.safer)}</b>. Il confronto termina all’apertura del piano successivo.{' Un piano è escluso da questo conteggio e resta nella simulazione del conto.' if m=='TR' else ''}</p>
        <h3>Patrimonio della combinazione rispetto a UNICA</h3>{relative_chart(m)}
        <h3>I {len(d)} piani modificati</h3><p class="meta">La cifra sulla destra indica il contributo al CAGR simulato del singolo cambio. Apri una data per vedere il confronto.</p>"""
        for r in d.itertuples():
            first=r.UNICA>.5
            old=r.UNICA if first else 1-r.UNICA
            new=r.Insieme if first else 1-r.Insieme
            a_vol,b_vol=(r.a_vol21,r.b_vol21) if first else (r.b_vol21,r.a_vol21)
            a_vote,b_vote=(r.quality_a,r.quality_b) if first else (r.quality_b,r.quality_a)
            profile='Rafforzamento' if r.stronger else 'Riduzione'
            effect=num(100*(r.r_Insieme-r.r_UNICA))+' punti percentuali' if r.valid else 'dato escluso per copertura insufficiente'
            msg='64 sedute complete' if r.complete else 'La storia usa chiusure precedenti per coprire i dati mancanti'
            color='pos' if r.contribution>0 else 'neg'
            block+=f"""<details><summary><span>{when(r.date)}<small>{pct(old)} → {pct(new)}</small></span><strong class="{color}">{num(100*r.contribution)} pp</strong></summary>
            <div class="inner"><b>{profile} del titolo sovrappesato</b>
            <p>Volatilità giornaliera a 21 sedute del sovrappesato {pct(a_vol)}, dell’altro titolo {pct(b_vol)}. Indicatori di stabilità favorevoli al primo {a_vote} su 8, al secondo {b_vote} su 8.</p>
            <p>Scarto lordo sulla coppia fino al {when(r.end)}, prima di costi e difese, pari a <b>{effect}</b>.</p>
            <p>Omettendo solo questo cambio, la differenza di CAGR rispetto a UNICA sarebbe <b>{num(r.delta_without*100)} pp</b>.</p>
            <small>{msg}.</small></div></details>"""
        sections.append(block+'</section>')
    return Path('lettore.template').read_text().replace('<!--TABLES-->',''.join(sections))
if __name__=='__main__':
    s=render()
    assert s.count('<details>')==50 and s.count('<section ')==3 and 'nan%' not in s
    Path('Perseo_HF07.html').write_text(s)
