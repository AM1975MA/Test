"""Riscontro delle misure dai percorsi salvati, senza richiamare modelli o motori."""
import numpy as np,pandas as pd
from pathlib import Path
assert __debug__
P=Path('g6priv')
with np.load('sim3/TR_nav.npz') as z,np.load('sim8/TR_mercato.npz') as tr:
    h=z['lungo_FULL_c1_H'][tr['mo']]
    strong=h[1:]/h[:-1]>=1.1-1.e-12
ord22=np.array([24<=i<47 and i!=30 for i in range(82)])
assert strong.sum()==13 and not strong[ord22].any()
def compare(y,o,r,a):
    assert y[0]==r.get('capitale',10000) or abs(y[0]-r.capitale)<.00001
    assert (y>0).all() and len(o)==r.ordini
    v=y[mo[a:]-mo[a]];f=v[1:]/v[:-1]
    near=lambda x,b:np.testing.assert_allclose(x,b,atol=2.e-6,rtol=0.)
    near(y[-1],r.finale);near(o['fee'].sum(),r.spese)
    near(100*(np.prod(f[strong[a:]])-1),r.forti)
    near(100*(np.prod(f[~strong[a:]])-1),r.get('altri',r.get('altri69')))
    draw=y/np.maximum.accumulate(y)-1
    near(100*draw.min(),r.calo)
    if a<=24:
        near(100*(np.prod(f[ord22[a:]])-1),r.ord22)
        near(100*(v[60-a]/v[24-a]-1),r.triennio)
        count=stall=0
        for i,k in enumerate(draw):
            count=count+1 if k<0 else 0
            stall+=int(count>=63 and mo[24]<i+mo[a]<=mo[60])
        assert r.stallo==stall
    if a==0:near(100*(v[48]/v[0]-1),r.get('prima24',100*(v[48]/v[0]-1)))
    assert np.all(o['day']>=mo[a])
tests=[];keys=['area','gruppo']
for suff,file in [('D','conto'),('B','B'),('O','O'),('E','start')]:
    rows=pd.read_csv(P/('completo'+suff+'.csv' if suff!='E' else 'ripartenze_tutte.csv'))
    assert len(rows)==dict(D=3348,B=2604,O=3348,E=1872)[suff]
    for m in ['TR','USA','EU']:
        with np.load('sim8/'+m+'_mercato.npz') as tr:mo=tr['mo']
        part=rows[rows.area==m]
        for g,b in part.groupby('gruppo'):
            with np.load(P/f'{m}_{g}_{file}.npz') as ar:
                for _,r in b.iterrows():
                    tag=r.scenario+r.regola
                    if suff=='E':tag+=str(r.partenza)+r.scala
                    compare(ar[tag],ar[tag+'o'],r,12*(r.get('partenza',2020)-2020))
            if suff=='O':
                with np.load(P/f'{m}_{g}_B.npz') as b0,np.load(P/f'{m}_{g}_O.npz') as o0,np.load(P/f'{m}_{g}_conto.npz') as d0:
                    for sc in ('c1','c2','s1','s2'):
                        for k in ('Z','I150','B'):
                            for j in ('','o'):
                                tok=sc+k+j
                                np.testing.assert_array_equal(o0[tok],b0[tok])
                                if k!='B':np.testing.assert_array_equal(b0[tok],d0[tok])
            if suff=='D':
                with np.load(P/f'{m}_{g}_rami.npz') as a0,np.load(P/f'{m}_{g}_stime.npz') as p0:
                    for i in [0,1]:
                        t=a0['h'][a0['size'][:,i]>0]
                        n=p0['num'][a0['size'][:,i]>0,i]
                        assert np.array_equal(n,np.array([np.sum(t+17<=j) for j in t]))
                    for k in ['D','J','V','M','U','R','D0']:
                        mask=p0['act'+k];tag='D' if k in ['D0','U','R'] else k
                        for j in [0,1]:
                            ix=mask==1-2*j
                            assert (a0['size'][ix,j]>0).all() and (p0[tag][ix,j]>(0 if k=='D0' else 10)).all()
        tests.append(dict(area=m,serie=suff,conti=len(part),repliche=len(part[part.gruppo=='FULL']),ordini=part.ordini.sum(),
                          saldi=int(part.saldi.sum()) if suff=='E' else len(part)*(mo[-1]+1)))
        print(suff,m,len(part),flush=True)
d=pd.DataFrame(tests);assert d.conti.sum()==11172
d.to_csv('g6/collaudo.csv',index=False)
print(d.sum(numeric_only=True))
