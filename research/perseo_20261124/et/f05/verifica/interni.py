"""Verifica di L e A dalle sole curve interne. Argomenti run F05, destinazione e area."""
from pathlib import Path
import math
import sys
import numpy as np
import pandas as pd

assert __debug__
P, O = map(Path, sys.argv[1:3])
m = sys.argv[3]
O.mkdir(exist_ok=True, parents=True)
with np.load(P/f'{m}_nav.npz') as z:
    d = pd.DatetimeIndex(z['days'])
mo = np.flatnonzero(~d.to_period('M').duplicated())
assert d.is_unique and d.is_monotonic_increasing and len(mo)==83
assert d[mo[27]].strftime('%Y-%m')=='2022-04' and d[mo[48]].strftime('%Y-%m')=='2024-01'
sel = pd.read_csv(P/f'{m}_scelte.csv')
assert (sel.area==m).all()
sel = sel.set_index(['gruppo','metodo','ramo','mese'])
assert sel.index.is_unique and len(sel)==31*2*2*34
groups = ['FULL']+[f'{n:02d}{half}' for n in range(1,16) for half in 'AB']
rows = []
with np.load(P/f'{m}_interni.npz') as z:
    assert len(z.files)==31*2*13
    for g in groups:
        for method in ('B','C'):
            book = [z[f'{g}_{method}_{k}'] for k in range(13)]
            assert all(len(v)==1+mo[81]-mo[27] and v[0]==10000 and np.all(v>0) for v in book)
            for i in range(48,82):
                # Troncare ogni curva prima del calcolo, includendo il saldo della sola apertura limite.
                cutoff = mo[i-1]
                months = [d[mo[j]].date().isoformat() for j in (i,i-1)]
                gap=int(mo[i]-cutoff)
                assert gap>5
                values = []
                losses = []
                for v in book:
                    a=v[:cutoff-mo[27]+1]
                    values.append(float(a[-1]))
                    losses.append(float(np.max((np.maximum.accumulate(a)-a)/np.maximum.accumulate(a))))
                for strategy in ('L','A'):
                    pnl = [math.log(x/10000.) for x in values]
                    if strategy=='A':
                        penalty = [max(0.,math.log((1.-losses[0])/(1.-dd))) for dd in losses]
                        pnl = [x-y for x,y in zip(pnl,penalty)]
                    winners = [j for j,x in enumerate(pnl) if x>=max(pnl)-1.e-12]
                    winner = winners[0]
                    r = sel.loc[(g,method,strategy,months[0])]
                    assert int(r.scelta)==winner and r.fino==months[1]
                    err = abs(values[winner]-r.saldo)
                    draw = max(abs(losses[winner]-r.calo), abs(losses[0]-r.calo_R))
                    score = abs(pnl[winner]-r.punteggio)
                    assert err<1.e-6 and draw<1.e-11 and score<1.e-11
                    rows.append(dict(area=m, universo='catalogo' if g=='FULL' else 'meta', metodo=method, ramo=strategy,
                                     scelta=winner, gruppo=g, mese=months[0], distanza=gap, pareggio=int(len(winners)>1),
                                     err_saldo=err,err_calo=draw,err_punteggio=score))
checks = pd.DataFrame(rows)
assert len(checks)==len(sel)
by = checks.groupby(['area','universo','metodo','ramo'])
out = by.agg(scelte=('scelta','size'),taglio_minimo_sedute=('distanza','min'),pareggi=('pareggio','sum'),
             err_saldo=('err_saldo','max'),err_calo=('err_calo','max'),err_punteggio=('err_punteggio','max'))
out.to_csv(O/f'scelte_{m}.csv',float_format='%.12g')
print(out.to_string())
