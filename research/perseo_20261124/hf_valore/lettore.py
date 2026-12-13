"""Generate a local, self-contained decision reader. Uses only published HF05 tables."""
from pathlib import Path
import pandas as pd
import numpy as np
from html import escape
from datetime import date

def fmt(x,places=2,sign=True):
    return (format(float(x),('+' if sign else '')+'.'+str(places)+'f')).replace('.',',').replace('-','−')
def pct(x,signed=False):
    return fmt(x*100,2,signed)+'%'
def pb(x):
    return fmt(x*10000)+' pb'
def when(d):
    return date.fromisoformat(d).strftime('%d/%m/%Y')
def label(x):
    return '50/50' if x else 'UNICA'
def line(desc,a,b):
    return '<tr><td>'+escape(desc)+'</td><td>'+a+'</td><td>'+b+'</td></tr>'
def tab(name):
    return pd.read_csv(Path('results')/(name+'.csv'),float_precision='round_trip')

def render():
    k=['market','date']
    table=tab('isolati').merge(tab('previsioni'),on=k,validate='1:1')
    table=table[table.pari_mix!=table.pari_vol].sort_values(k)
    assert len(table)==18 and table.eligible.all() and table.after.notna().all()
    overall=tab('conto_confronti')
    overall=overall[overall.arm.eq('pari_mix')].set_index(['market','ref'])
    market={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
    predicted=tab('principale').query('arm=="mix" and metric=="ev"').set_index(['market','ref'])
    caveats={
        'USA':'Cinque cambi su sei aiutano. Tre mesi spiegano più dell’intero vantaggio del conto su UNICA.',
        'EU':'Il 2 giugno 2025 il beneficio lordo di 3,227 punti base si ferma appena sotto i 3,254 di costo stimato.',
        'TR':'Il 2 novembre 2023 i due modelli concordavano sul 50/50. Per questo la data manca qui. Con i prezzi rettificati, senza quella scelta il margine su UNICA passa da +0,34 a −0,67 punti di CAGR.'}
    body=[]
    for m,name in market.items():
        d=table[table.market==m]
        assert len(d)==6
        direct=overall.at[(m,'UNICA'),'delta']
        marginal=overall.at[(m,'pari_vol'),'delta']
        good=((d.after>0)==d.pari_mix).sum()
        body.append(f"""<section id="{m}"><div class="top"><h2>{name}</h2><b>{good} di 6 cambi favorevoli</b></div>
        <div class="summary"><div><small>CAGR rispetto a UNICA</small><strong>{fmt(100*direct)} punti</strong></div>
        <div><small>CAGR rispetto alla stessa regola senza Toto</small><strong>{fmt(100*marginal)} punti</strong></div></div>
        <p>Nei 45 mesi comuni l’errore quadratico medio sul sovrappeso scende del <b>{fmt(predicted.at[(m,'vol'),'pct'],2,False)}%</b> con Toto. Rispetto alla previsione di vantaggio nullo, la riduzione è <b>{fmt(predicted.at[(m,'zero'),'pct'])}%</b>. Un numero negativo indica un errore maggiore.</p>
        <p>{caveats[m]}</p>
        <p class="hint">Apri una data per confrontare le stime con l’esito del singolo cambio.</p>""")
        for r in d.itertuples():
            effect=r.after if r.pari_mix else -r.after
            kind='pos' if effect>=0 else 'neg'
            explain='Con Toto si passa al 50/50' if r.pari_mix else 'Con Toto si mantiene UNICA'
            cost=r.cost
            assert np.isclose(-r.exposure*r.ev_mix-cost,r.benefit_mix) and (r.benefit_mix>0)==r.pari_mix
            left=label(r.pari_vol);right=label(r.pari_mix)
            a=r.exposure*r.ev_vol;b=r.exposure*r.ev_mix
            txt=''.join([line('Probabilità che H renda meno',pct(r.p_vol),pct(r.p_mix)),
              line('Vantaggio di H se vince',pct(r.G_vol),pct(r.G_mix)),
              line('Svantaggio di H se perde',pct(r.L_vol),pct(r.L_mix)),
              line('Valore lordo del sovrappeso',pb(a),pb(b)),
              line('Costo del cambio e rientro',pb(cost),pb(cost)),
              line('Beneficio netto del 50/50',pb(r.benefit_vol),pb(r.benefit_mix)),
              line('Piano scelto',left,right)])
            member='Incluso nei 45 mesi comuni' if r.common else 'Fuori dai 45 mesi comuni'
            detail=f"""<details><summary><span><b>{when(r.date)}</b><small>{explain}</small></span><strong class="{kind}">{fmt(effect*100)} pp</strong></summary>
            <div class="inside"><p>Peso iniziale di H nella coppia <b>{pct(r.weight_h)}</b> · Esposizione prevista <b>{pct(r.exposure)}</b></p>
            <table><thead><tr><th>Prima dell’apertura</th><th>Senza Toto</th><th>Con Toto</th></tr></thead><tbody>{txt}</tbody></table>
            <p class="outcome"><b>Esito del 50/50 rispetto a UNICA</b><br>Al piano del {when(r.end)} il passaggio al 50/50 valeva {pct(r.before,True)}. All’apertura del {when(r.next_open)}, una seduta dopo la data prevista per il nuovo piano, valeva {pct(r.after,True)}.</p>
            <p>Seguire il modello con Toto invece dello stesso modello senza Toto avrebbe cambiato il rendimento di questa finestra di <b class="{kind}">{fmt(effect*100)} punti</b>, a parità di stato iniziale.</p>
            <small>{member}</small></div></details>"""
            body.append(detail)
        body.append('</section>')
    return Path('lettore.template').read_text().replace('<!--EVIDENCE-->',''.join(body))
if __name__=='__main__':
    page=render()
    assert page.count('<details>')==18 and page.count('<section ')==3 and 'nan%' not in page
    Path('Perseo_HF05.html').write_text(page)
