"""Scomposizione ex post delle variazioni del conto da apertura ad apertura."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import S
assert __debug__
T,Z,W,D,A,O=map(Path,sys.argv[1:7]);O.mkdir(parents=True,exist_ok=True)
m='TR'
with np.load(T/'TR_mercato.npz') as e:
    days,mo,op,div,bm=[e[k] for k in ('days','mo','op','div','bm')]
    bm=int(bm)
x=pd.read_csv(A/'mensili.csv').query("area=='TR'")
forte=x.forte.values.astype(bool);crit=(~forte)&(x.t.values>=24)&(x.t.values<47)
col=['mov_indice','mov_altri','scarto_stop','scarto_altri','commissioni']
def analizza(path,sc,k):
    key='lungo_FULL_'+sc+'_'+k
    with np.load(path/'TR_nav.npz') as a:nav=a[key]
    with np.load(path/'TR_ordini.npz') as a:o=a[key]
    # Comprende tutte le variazioni di possesso dell'ETF indice, anche se compare tra gli attivi.
    ids,j=np.unique(o['id'].astype(int),return_inverse=True)
    t=o['day'].astype(int);q=o['qty'];p=o['price'];st=o['stop']==1
    pos=np.zeros((len(days),len(ids)));np.add.at(pos,(t,j),q)
    pos=pos.cumsum(0);assert pos.min()>=0
    diff=np.diff(op[:,ids],axis=0)+div[1:,ids]
    pnl=pos[:-1]*diff
    def cash(v):return np.bincount(t,weights=v,minlength=len(days))[:-1]
    slip=q*(op[t,ids[j]]-p)
    attrib=np.column_stack([pnl[:,ids==bm].sum(1),pnl[:,ids!=bm].sum(1),
                              cash(slip*st),cash(slip*~st),-cash(o['fee'])])
    err=np.max(abs(attrib.sum(1)-np.diff(nav)))
    assert err<1.e-7
    pts=100*np.add.reduceat(attrib,mo[:-1],axis=0)/nav[mo[:-1],None]
    rr=nav[mo[1:]]/nav[mo[:-1]]-1
    np.testing.assert_allclose(pts.sum(1),rr*100,atol=1.e-8,rtol=0.)
    return rr,pts,err
rows=[];agg=[]
for sc in S:
    z,b,err0=analizza(Z,sc,'Z')
    for k,path in [('h',D),('D',W),('P',W),('p',D)]:
        r,c,err=analizza(path,sc,k);d=c-b
        for t,dt in enumerate(days[mo[:-1]]):
            rows.append(dict(scenario=sc,regola=k,mese=str(dt)[:7],ordinario22=int(crit[t]),forte=int(forte[t]),
                       delta=100*(r[t]-z[t]),**dict(zip(col,d[t]))))
        for seg,mask in [('ordinari22',crit),('forti',forte),('intero',np.ones(82,bool))]:
            # Sostituzione progressiva di un mese: passato della variante, futuro di Z.
            u=r[mask];v=z[mask];w=np.r_[1.,np.cumprod(1+u)[:-1]]*np.r_[np.cumprod(1+v[::-1])[-2::-1],1.]
            total=100*(np.prod(1+u)-np.prod(1+v));contrib=w@d[mask]
            assert abs(total-contrib.sum())<1.e-7
            agg.append(dict(scenario=sc,regola=k,segmento=seg,delta=total,**dict(zip(col,contrib)),scarto_saldo_max=max(err,err0)))
for tag,data in [('mensile',rows),('composta',agg)]:
    pd.DataFrame(data).to_csv(O/('attribuzione_TR_'+tag+'.csv'),index=False,float_format='%.11g')
print('OK')
