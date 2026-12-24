"""Exploratory sensitivity with a different preprocessing and initialisation, separate from registered results."""
from inputs import *
from neural import archs,rates
def stop(v):
    best=0
    for i in range(1,len(v)):
        if v[i]<v[best]-.0001:best=i
        if i-best>=4:break
    return best
rows=[]
for m in areas:
    parts=[dict(np.load(p)) for p in sorted(Path('priv7').glob(m+'net*.npz'))]
    raw=np.nansum([a['pred'] for a in parts],0);traces=np.vstack([a['traces'] for a in parts])
    data=dict(np.load('priv7/'+m+'X.npz'));t=data['month'];p=data['prior']
    assert np.array_equal((raw>0).all((1,2)),(p!=0)&(t>=10))
    pred=np.full((len(t),8),np.nan)
    for j,date,tr,te,X,Z,Y,W,base,tm,last in stages(m):
        if j<21:continue
        val=tm>=10;w=W[val]/sum(W[val])
        l=np.einsum('i,ijk->jk',w,(raw[tr[val]]-Y[val,None,None])**2)
        opts=[]
        for i,v in enumerate(l):
            e=stop(v)
            opts.append((int(traces[traces[:,1]==i,2][0]),e+1,rates[i%2],v[e],i))
        def pick(os):return min(r for r in os if r[3]<=min(z[3] for z in os)+.001)
        for k,os in enumerate([opts[:10]]+[opts[h:h+2] for h in range(0,14,2)]):
            params,e,lr,br,i=pick(os);pr=raw[:,i,e-1]
            a=max(a for a in [0,.10,.15,.20,.25] if not np.any((pr[tr[val]]<a)&(Y[val]==1)))
            pred[te,k]=pr[te]
            rows.append(dict(m=m,date=date,model=(['Alt']+archs)[k],choice=archs[i//2],params=params,epochs=e,lr=lr,brier=br,threshold=a))
    np.save('priv7/'+m+'alt.npy',pred[t>=21])
save(rows,'alternative')
