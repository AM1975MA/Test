"""F18. Scomposizione giornaliera contro capitale interamente investito nel benchmark."""
from pathlib import Path
import numpy as np,pandas as pd
from criteri import G,S
assert __debug__
out=Path('f18/risultati');fields=['esposizione','selezione','stop_intraday','slittamento','altri_prezzi','fisso','variabile']
def calcola(v,a,sc):
    ids,ix=np.unique(a['id'].astype(int),return_inverse=True)
    t=a['day'].astype(int);q=a['qty'];p=a['price'];st=a['stop']==1
    pos=np.zeros((len(v),len(ids)));np.add.at(pos,(t,ix),q)
    pos=pos.cumsum(0);assert pos.min()>=0
    val=(pos[:-1]*op[:-1,ids]).sum(1)
    pnl=(pos[:-1]*(np.diff(op[:,ids],axis=0)+div[1:,ids])).sum(1)
    def cash(v):return np.bincount(t,weights=v,minlength=n)[:-1]
    eps=S[sc][3]*.0001
    sl=np.where(st,q*p*eps/(1-eps),0)
    px=q*(op[t,ids[ix]]-p)
    diff=np.column_stack(((val-v[:-1])*ri,pnl-val*ri,cash(px*st-sl),cash(sl),cash(px*~st),cash(-np.ones(len(t))),cash(1-a['fee'])))
    r=v[1:]/v[:-1]-1;comp=diff/v[:-1,None]
    np.testing.assert_allclose(ri+comp.sum(1),r,atol=2e-13,rtol=0)
    for tag,mask in masks.items():
        use=mask[month];x=r[use];b=ri[use]
        # Crescita del conto fino a ieri e del benchmark da domani, con unita' investita all'inizio.
        l=np.r_[1.,np.cumprod(1+x)[:-1]];u=np.r_[np.cumprod(1+b[::-1])[-2::-1],1.]
        parts=100*(l*u)@comp[use];tot=100*((1+x).prod()-1);base=100*((1+b).prod()-1)
        assert abs(base+sum(parts)-tot)<1e-8
        yield dict(area=m,gruppo=g,scenario=sc,regola=k,periodo=tag,n=mask.sum(),effettivo=tot,indice=base,
                  quota_media=100*np.mean((val/v[:-1])[use]),costi=parts[-2:].sum(),scarto_asta=parts[2:5].sum(),
                  **dict(zip(fields,parts)))
rows=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        mo,op,div,ok,bm=[e[t] for t in ('mo','op','div','ok','bm')]
    bm=int(bm);n=len(op);month=np.repeat(np.arange(82),np.diff(mo))
    ri=(np.diff(op[:,bm])+div[1:,bm])/op[:-1,bm];ind=np.arange(82)
    with np.load(f'sim3/{m}_nav.npz') as H:
        for folder,nomi in [('sim13r','Z'),('sim17r','g'),('sim18','LBMSEP')]:
            with np.load(f'{folder}/{m}_nav.npz') as nav,np.load(f'{folder}/{m}_ordini.npz') as orders:
                for g in G:
                    h=H[f'lungo_{g}_c1_H'][mo]
                    strong=h[1:]/h[:-1]>=1.1
                    masks=dict(ord22=(ind>=24)&(ind<47)&~strong,ord44=(ind<47)&~strong,forti=strong,tutto=ind>=0)
                    for sc in (S if g=='FULL' else ['c1']):
                        for k in nomi:
                            kk=f'lungo_{g}_{sc}_{k}'
                            rows.extend(calcola(nav[kk],orders[kk],sc))
    print(m,'ok',flush=True)
d=pd.DataFrame(rows)
d[d.gruppo=='FULL'].to_csv(out/'attribuzione.csv',index=False,float_format='%.10g')
d[d.gruppo!='FULL'].groupby(['area','scenario','regola','periodo']).mean(numeric_only=True).reset_index().to_csv(out/'attribuzione_panieri.csv',index=False,float_format='%.10g')
print(d.query("area=='TR' and gruppo=='FULL' and scenario=='c1' and periodo=='ord22'").round(4).to_string(index=False))
