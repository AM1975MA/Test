"""Riscontro di saldi, misure e proposte dal pacchetto estratto, senza simulatore né listini."""
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
P=Path('f23tr/risultati');V=Path('simtr')
R=pd.read_csv(P/'risultati.csv');M=pd.read_csv(P/'mensili.csv');A=pd.read_csv(P/'annuali.csv')
def eq(x,y):np.testing.assert_allclose(x,y,rtol=0,atol=1.e-5)
checks=[]
for s in ('c1','c2','s1','s2'):
    z=np.load(V/(s+'.npz'));mo=z['mo']
    vfy=pd.read_csv(P/(s+'_verifica.csv')).set_index('conto')
    ch=pd.read_csv(V/(s+'_scelte.csv'))
    data=z['stime'];ii=ch[ch.motivo=='graduatoria']
    assert len(data)==ii.idonei.sum()
    for r in ii.itertuples():
        u=data[(data[:,0]==r.h)&(data[:,1]==r.proposto)]
        assert len(u)==r.idonei==len(np.unique(u[:,2]))
        assert (r.k-r.h)==int(s[-1])
        eq(u[u[:,2]==r.proposto,3],r.prima_pb);eq(u[u[:,2]==r.scelto,3],r.dopo_pb)
        assert np.max(u[:,3])-r.dopo_pb<1.01e-9
        assert r.scelto in z['ids'][r.h]
    for r in R[R.scenario==s].itertuples():
        k=r.conto;y=z[k];o=z['ordini_'+k]
        x=M[(M.scenario==s)&(M.conto==k)]
        a=A[(A.scenario==s)&(A.conto==k)]
        assert len(x)==82 and len(a)==7 and x.ordinario22.sum()==22 and x.forte.sum()==13
        assert len(o)==r.ordini==vfy.loc[k,'ordini']==x.ordini.sum()==a.ordini.sum()
        eq(a.costi.sum(),o['fee'].sum());eq(x.costi.sum(),r.spese)
        eq(y[-1],r.finale);eq(y[mo[1:]],10000*(1+x.rendimento.to_numpy()/100).cumprod())
        eq(r.finale,10000*(1+a.rendimento/100).prod())
        eq(r.ord22,100*((1+x[x.ordinario22==1].rendimento/100).prod()-1))
        eq(r.r36,100*(y[mo[60]]/y[mo[24]]-1))
        eq(r.forti,100*((1+x[x.forte==1].rendimento/100).prod()-1))
        assert x[x.forte==1].rendimento.ge(10-1e-8).sum()==r.numero
        wait=0;top=0;count=0;count36=0;low=0
        for i,v in enumerate(y):
            wait=wait+1 if v<top else 0;top=max(top,v);low=min(low,v/top-1)
            if wait>=63:
                count+=1
                if mo[24]<i<=mo[60]:count36+=1
        assert count==r.stallo82==a.stallo.sum() and count36==r.stallo36
        eq(100*low,r.MaxDD)
        assert vfy.loc[k,'errore_max']<1e-7
        checks.append((s,k,len(o)))
    z.close()
assert len(checks)==28
print('OK',len(checks),'conti',sum(r[-1] for r in checks),'eseguiti',len(M),'mesi-conto')
