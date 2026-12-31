"""Riscontro del pacchetto da archivi privati generati. Nessun import dai modelli o dal simulatore."""
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
V=Path('sim25');Q=Path('f25/risultati')
audit=pd.read_csv(V/'audit.csv').set_index(['area','gruppo','scenario','conto'])
stats=pd.read_csv(V/'tutti.csv').set_index(audit.index.names)
assert len(stats)==2640 and len(audit)==2628
mm=pd.concat([pd.read_csv(Q/('mensili_'+s+'.csv')) for s in ['c1','c2','s1','s2']])
def eq(x,y):np.testing.assert_allclose(x,y,atol=.00002,rtol=0.)
summary=[];count=0
for m in ('TR','USA','EU'):
    P=V/m
    with np.load(P/'previsioni.npz') as z:rows=z['righe']
    assert np.isfinite(rows).all() and (rows[:,-1]>=0).all() and (rows[:,-1]<=1).all()
    for pair in [rows[:,2:4],rows[:,-2:]]:
        assert pair.min()>=0 and pair.sum(axis=1).max()<1.+1e-10
    full=mm[mm.area==m]
    for g in sorted(set(audit.loc[m].index.get_level_values('gruppo'))):
        reg=pd.read_csv(P/(g+'_scelte.csv'))
        for n in 'ABCDE'+('G' if g=='FULL' else ''):
            a=reg[reg.conto==n]
            assert len(a)>0
            if n in 'ABC':assert (a.scelto==a[n]).all()
            else:
                changed=a.scelto!=a.b
                assert (a[changed].C==a[changed].scelto).all()
                assert a[changed].durata.isin([5,10,21]).all()
                if n!='D':assert (changed==(a.margine>0)).all()
        with np.load(P/(g+'_conti.npz')) as z:
            for sc in ['c1','c2','s1','s2']:
                for c in ('OZABCDEgG' if g=='FULL' else 'OZABCDE'):
                    k=(m,g,sc,c);row=stats.loc[k];au=audit.loc[k]
                    cod=sc+'_'+c;ar=z
                    if c in 'EG' and g=='FULL' and not (reg[(reg.scenario==sc)&(reg.conto==c)].margine>0).any():
                        ref=sc+('_O' if c=='E' else '_g')
                        for end in ('','_ord'):np.testing.assert_array_equal(ar[ref+end],ar[cod+end])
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
assert count==2628
with np.load(V/'TR/stallo.npz') as z:
    for s in ['c1','c2','s1','s2']:
        for k in 'LSP':
            nav=z[s+'_'+k];o=z[s+'_'+k+'_ord']
            row=stats.loc[('TR','FULL',s,k)]
            eq(o['fee'].sum(),row.costi);eq(nav[-1],row.finale)
            eq(100*(nav/np.maximum.accumulate(nav)-1).min(),row.MaxDD)
            f=mm[(mm.area=='TR')&(mm.scenario==s)&(mm.conto==k)]
            eq(1e4*np.cumprod(1+f.rendimento/100),f.saldo)
            assert len(f)==82 and f.stallo.sum()==row.stallo82
assert len(mm)==120*82
a=pd.read_csv(Q/'bande.csv')
assert len(a)==720 and not ((a.variabile==1)&(a.basso>0)).any()
print('OK',count,len(mm),audit.saldi.sum(),audit.ordini.sum())
pd.DataFrame(summary).to_csv(Q/'riscontro.csv',index=False)
