"""Riscontro del pacchetto da archivi privati generati. Nessun import dai modelli o dal simulatore."""
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
V=Path('sim24');Q=Path('f24/risultati')
audit=pd.read_csv(V/'audit.csv').set_index(['area','gruppo','scenario','conto'])
stats=pd.read_csv(V/'tutti.csv').set_index(audit.index.names)
assert len(stats)==3004 and len(audit)==3000
mm=pd.concat([pd.read_csv(Q/('mensili_'+s+'.csv')) for s in ['c1','c2','s1','s2']])
def eq(x,y):np.testing.assert_allclose(x,y,atol=.00002,rtol=0.)
summary=[];count=0
for m in ('TR','USA','EU'):
    P=V/m
    with np.load(P/'previsioni.npz') as z:rows=z['righe']
    assert np.isfinite(rows).all() and (rows[:,-1]>=0).all() and (rows[:,-1]<=1).all()
    full=mm[mm.area==m]
    for g in sorted(set(audit.loc[m].index.get_level_values('gruppo'))):
        x=pd.read_csv(P/(g+'_R_scelte.csv'))
        acts=x[x.motivo=='confronto']
        changes=acts[acts.scelto!=acts.b]
        assert (changes.scelto==changes.suggerito).all() and (changes.n_date>=8).all()
        assert (changes.saldo1>0).all() and (changes.saldo2>0).all() and (changes.ultimo+5<=changes.h).all()
        reg=pd.read_csv(P/(g+'_scelte.csv')).query('motivo=="confronto"')
        for n in list('ABCDE')+(['G'] if g=='FULL' else []):
            z=reg[reg.conto==n]
            assert (z.scelto==z['E' if n=='G' else n]).all()
        with np.load(P/(g+'_conti.npz')) as z,np.load(P/(g+'_R.npz')) as r:
            for sc in ['c1','c2','s1','s2']:
                for c in ('OZABCDEgGR' if g=='FULL' else 'OZABCDER'):
                    k=(m,g,sc,c);row=stats.loc[k];au=audit.loc[k]
                    cod=sc+'_'+c;ar=r if c=='R' else z
                    v=ar[cod];o=ar[cod+'_ord'];dd=100*(v/np.maximum.accumulate(v)-1)
                    assert len(v)==au.saldi and v[0]==10000
                    assert len(o)==au.ordini==row.eseguiti and np.min(v)>0
                    eq(v[-1],row.finale);eq(min(dd),row.MaxDD);eq(o['fee'].sum(),row.costi)
                    assert au.errore_max<1.e-7 and au.cassa_min>=-1.e-7 and au.margine_min>=-1.e-7
                    if g=='FULL':
                        f=full[(full.scenario==sc)&(full.conto==c)]
                        assert len(f)==82
                        eq(1e4*np.cumprod(1+f.rendimento/100),f.saldo)
                        eq(100*((1+f[f.ordinario==1].rendimento/100).prod()-1),row.ordinari)
                        eq(100*(f.saldo.iloc[59]/f.saldo.iloc[23]-1),row.r36)
                        assert f.stallo.sum()==row.stallo82 and f.iloc[24:60].stallo.sum()==row.stallo36
                        assert f[f.forte==1].rendimento.ge(10-1e-8).sum()==row.numero
                        summary.append(dict(area=m,scenario=sc,conto=c,strumenti_previsioni=len(np.unique(rows[:,1])),
                                distinti_acquistati=len(set(o['id'][o['qty']>0])),viste=len(rows),
                                stallo=int(row.stallo36),saldi=len(v),ordini=len(o),errore=au.errore_max))
                    count+=1
assert count==3000
print('OK',count,len(mm),audit.saldi.sum(),audit.ordini.sum())
pd.DataFrame(summary).to_csv(Q/'riscontro.csv',index=False)
