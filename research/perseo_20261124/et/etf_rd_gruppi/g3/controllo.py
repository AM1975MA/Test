"""Riscontro finale indipendente dalle funzioni di sintesi. Avviare dalla radice."""
import numpy as np,pandas as pd,sys
from pathlib import Path
assert __debug__
P=Path('g3priv')
def table(n):return pd.read_csv('g3/'+n+'.csv')
t=table('estesi');test=table('intervalli');v=table('riscontri');f=table('controlli_W')
assert len(t)==7068 and len(test)==1764 and len(v)==372 and len(f)==48
assert (v.min_cassa>=-1.e-6).all() and (v.margine>=-1.e-6).all() and v.max_errore.max()<1.e-7 and f.errore_max.max()<1.e-7
assert (v.conti.sum(),v.saldi.sum(),v.eseguiti.sum())==(7500,13005000,8180929)
groups=sorted(t.gruppo.unique());assert len(groups)==31
with np.load('gpriv/conti.npz') as z:strong=z['strong'];ord22=z['ordinary']
def check(a,b):np.testing.assert_allclose(a,b,rtol=2.e-8,atol=2.e-8)
count=0
for m in ('TR','USA','EU'):
    with np.load('sim8/'+m+'_mercato.npz') as e:
        dates=e['days'];mo=e['mo']
        assert np.array_equal(mo,np.where(np.r_[True,np.diff(dates.astype('datetime64[M]').astype(int))!=0])[0])
    sm=t[t.area==m]
    for g in groups:
        sub=sm[sm.gruppo==g]
        def file(tag):return np.load(P/(m+'_'+g+'_'+tag+'.npz'))
        with file('state') as z,file('conto') as a,file('tassi') as b,file('exec') as c,file('liq') as d:
            h=z['h']
            for x in (a,b):
                use=x['sel']>=0
                assert (h[use]-x['last'][use]>=5).all()
                check(x['target'][:,0],z['effects'][:,:,2].mean(1))
            for sc in ('c1','c2','s1','s2'):
                for src in (a,b,c,d):
                    for tag in src.files:
                        if not tag.startswith(sc) or len(tag)!=3:continue
                        k=tag[2];y=src[tag];q=sub[(sub.scenario==sc)&(sub.metodo==k)].iloc[0]
                        fct=y[mo[1:]]/y[mo[:-1]]
                        check(y[-1],q.finale);check((fct.prod()-1)*100,q.intero)
                        check((fct[strong].prod()-1)*100,q.forti);check((fct[~strong].prod()-1)*100,q.altri69)
                        check((fct[ord22].prod()-1)*100,q.ord22)
                        check((y[mo[60]]/y[mo[24]]-1)*100,q.triennio)
                        check((y[mo[48]]/10000-1)*100,q.prima2024)
                        check((y[mo[72]]/10000-1)*100,q.fino2025)
                        check(100*(min(y/np.maximum.accumulate(y))-1),q.dd)
                        if g=='FULL':
                            high=y[0];age=0;stall=0
                            for j,u in enumerate(y):
                                if u>=high:age=0;high=u
                                else:age+=1
                                if mo[24]<j<=mo[60] and age>=63:stall+=1
                            assert q.stallo==stall
                        count+=1
    print(m,count,flush=True)
assert count==len(t)
for i,r in table('attribuzione').iterrows():check(sum([r.ritardo,r.volume,r.tariffa,r.scarto_stop]),r.totale)
print('Verifica di conti, periodi, precisione, finestre e differenziali completata.')
