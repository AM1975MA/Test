"""Additional descriptive paired analysis. Same calendar and fixed predictions, no retuning."""
from daily import *
rows=[]
for m in areas:
    a=pd.read_csv('p9/months_'+m+'.csv')
    for g in ['cat','A2_dec']:
        for metric in ['event','direction']:
            b=a[a.scope==g].pivot(index='date',columns='model',values=metric)
            assert len(b)==34
            for L in (3,6):
                rng=np.random.default_rng(814+L)
                idx=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
                for k in ['chance','D','U','P']:
                    d=(b.G-(.5 if k=='chance' else b[k])).to_numpy()
                    v=d[idx];cnt=np.isfinite(v).sum(1)
                    boot=np.nansum(v,1)[cnt>0]/cnt[cnt>0]
                    lo,hi=np.quantile(boot,[.025/8,1-.025/8])
                    rows.append(dict(area=m,scope=g,metric=metric,vs=k,L=L,months=sum(np.isfinite(d)),advantage=np.nanmean(d),lo=lo,hi=hi,undefined=sum(cnt==0)))
save(rows,'rank_bands')
