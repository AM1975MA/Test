"""Controlli separati sui valori noti prima dell’ordine e sul volume di esecuzione."""
from stima35 import *
from insieme35 import nomi
def test(m):
    op,lo,pc,ok,_,med,_=conto.griglia(m,m=='TR')
    if m=='TR':
        with np.load(root/'conto_TR/barre.npz') as z:
            o,l,h,close,vol,_,_,obs=np.moveaxis(z['raw'],2,0)
        valid=(obs==1)&(vol>0)&(l>0)&(h>=l)&(close>0)&(o>0)&(o<=h+1e-6)&(o>=l-1e-6)
        price=pd.DataFrame(np.where(valid,close,np.nan)).ffill().shift().values
        volume=pd.DataFrame(np.where(valid,vol,0.)).shift().rolling(20).median().values
    else:
        days=pd.DatetimeIndex(conto.carica(m)['dates'])
        with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
            ix=pd.DatetimeIndex(raw['dates']).get_indexer(days);assert ix.min()>=20
            u=raw['volume'];vol=u[ix]
            volume=pd.DataFrame(u).fillna(0.).shift().rolling(20).median().values[ix]
        price=conto.carica(m)['C'][:-1,:-2];price=np.vstack([np.full_like(price[:1],np.nan),price])
    eq=np.isfinite(price)
    np.testing.assert_allclose(pc[:,:eq.shape[1]][eq],price[eq],atol=1.e-10,rtol=0.)
    np.testing.assert_allclose(med[20:],volume[20:])
    rows=[]
    for g in gruppi:
        with np.load(q/f'stime_{g}_{m}.npz') as a:
            ca=a['cand'];t=a['ix'][ca>=0];ci=ca[ca>=0]
        np.testing.assert_allclose(pc[t,ci],price[t,ci])
        assert (volume[t,ci]*price[t,ci]>=47500).all()
        with np.load(q/f'run_{g}_{m}.npz') as ar:
            b=ar['bounds0'];r=ar['r0'];f=ar['f0']
            assert (vol[f['day'],f['id']]>0).all()
            for k,idx in zip(nomi,r):
                ff=f[b[idx]:b[idx+1]]
                row=ff['day'].astype(int);col=ff['id'].astype(int)
                assert np.allclose(pc[row[row>0],col[row>0]],price[row[row>0],col[row>0]],equal_nan=False)
                usage=abs(ff['qty'])/vol[row,col]
                rows.append([m,g,k,len(t),len(ff),sum(row==0),sum(usage>1.),sum(usage>.1),sum(usage>.01),100*usage.max()])
    return rows
if __name__=='__main__':
    rows=sum([test(m) for m in aree],[])
    df=pd.DataFrame(rows,columns='area gruppo metodo alternative ordini giorno0 oltre100 oltre10 oltre1 quota_max_pct'.split())
    save('capienza',df)
    print(df.sum(numeric_only=True))
