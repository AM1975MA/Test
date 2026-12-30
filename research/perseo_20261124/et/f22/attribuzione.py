"""Contributi in punti percentuali su capitale di inizio mese e differenze concatenate esatte."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import S
out=Path('f22/risultati')
terms=['posizioni','esecuzione','costi']
def pieces(v,o,e):
    days=e['days'];mo=e['mo'];op=e['op'];div=e['div']
    days_count=len(days)-1
    n=len(mo)-1
    a,b=np.unique(o['id'],return_inverse=True)
    ch=np.zeros((days_count,len(a)))
    np.add.at(ch,(o['day'],b),o['qty'])
    pos=ch.cumsum(0);assert pos.min()>=0
    inc=(pos*(op[1:,a]-op[:-1,a]+div[1:,a])).sum(1)
    fill=np.bincount(o['day'],weights=o['qty']*(op[o['day'],o['id']]-o['price']),minlength=days_count)
    costs=-np.bincount(o['day'],weights=o['fee'],minlength=days_count)
    vals=np.stack((inc,fill,costs)).T
    np.testing.assert_allclose(vals.sum(1),np.diff(v),rtol=0,atol=1.e-7)
    return np.add.reduceat(vals,mo[:-1],axis=0)/v[mo[:-1],None]
def concat(A,B,mask):
    a=A[mask];b=B[mask];x=1+a.sum(1);y=1+b.sum(1)
    # Sostituzione progressiva di B con A da sinistra a destra.
    weight=np.r_[1,x[:-1].cumprod()]*np.r_[y[:0:-1].cumprod()[::-1],1.]
    result=(a-b)*weight[:,None]*100
    np.testing.assert_allclose(result.sum(),(x.prod()-y.prod())*100,atol=1.e-8)
    return result
rows=[];months=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as data:
        e={k:data[k] for k in ['op','div','days','mo']}
    mo=e['mo'];t=np.arange(82)
    with np.load(f'sim3/{m}_nav.npz') as H:h=H['lungo_FULL_c1_H'][mo]
    forte=h[1:]/h[:-1]>=1.1
    with np.load(f'sim22/{m}_nav.npz') as v, np.load(f'sim22/{m}_ordini.npz') as o,np.load(f'sim22d/{m}_nav.npz') as vd,np.load(f'sim22d/{m}_ordini.npz') as od:
        for sc in S:
            results={}
            for name in 'ZgMBNFRTQP':
                kk=f'lungo_FULL_{sc}_{name}'
                results[name]=pieces(v[kk],o[kk],e)
            chiaveD=f'lungo_FULL_{sc}_P'
            results['D']=pieces(vd[chiaveD],od[chiaveD],e)
            for name,base in [('T','Z'),('T','g'),('D','P'),('D','Z'),('P','Z'),('P','g'),('P','T'),('P','Q'),('M','g'),('B','M'),('N','g'),('F','N'),('R','F'),('T','R'),('Q','T'),('g','Z')]:
                for tag,mask in [('ord22',(t>=24)&(t<47)&~forte),('ord44',(t<47)&~forte),('forti',forte),('continuo',(t>=24)&(t<47)),('intero',t>=0),('dal2024',t>=48),('periodo36',(t>=24)&(t<60)),('anno24',(t>=48)&(t<60))]:
                    a=concat(results[name],results[base],mask)
                    meta=dict(area=m,scenario=sc,regola=name,base=base,periodo=tag)
                    rows.append(dict(**meta,mesi=len(a),delta_pp=a.sum(),**dict(zip(terms,a.sum(0))),
                        mesi_sopra=(a.sum(1)>1.e-7).sum(),mesi_sotto=(a.sum(1)<-1.e-7).sum()))
                    if name in 'TP' and base=='Z' and sc=='c1' and tag in ['ord22','forti','periodo36','intero']:
                        for i,q in zip(np.flatnonzero(mask),a):
                            months.append(dict(**meta,mese=str(e['days'][mo[i]])[:7],delta_pp=q.sum(),**dict(zip(terms,q))))
    print(m,flush=True)
for k,rowsx in [('attribuzione',rows),('mesi_attribuiti',months)]:
    pd.DataFrame(rowsx).to_csv(out/(k+'.csv'),index=False,float_format='%.10g')
