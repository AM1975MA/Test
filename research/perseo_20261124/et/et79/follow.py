"""ET80B and ET82B. Diagnostic only."""
from train import *
from score import rho
def predict():
    db,_=panel();rows=[];fits=[]
    orig=unpack('pred')
    for cut in sorted({quarter(t.dt) for t in db.values() if t.dt>='2022'}):
        blocks=[packtrain(old([v for v in db.values() if v.m==m],cut)) for m in M]
        def solve(ids):
            a,x,y,w=[np.concatenate(v) for v in zip(*blocks)];w=w/3
            scale=np.sqrt(w@(a-(w@a))**2)
            z=(x/scale)[:,ids];b=np.zeros(8)
            b[ids]=np.linalg.solve((z.T*w)@z+.1*np.eye(len(ids)),(z.T*w)@y)/scale[ids]
            return b
        b=solve(list(range(8)))
        allb=dict(full=b,fixed=b*np.array([1,0,1,1,1,1,1,1]),no2=solve([0,2,3,4,5,6,7]),tech=solve([3,4,5,6,7]))
        for k,r in allb.items():fits.append(dict(cut=cut,model=k,**dict(zip(X,r))))
        for t in db.values():
            if quarter(t.dt)!=cut:continue
            u=orig[(orig.market==t.m)&(orig.date==t.dt)].sort_values('position')
            v={k:(centered(t.x)@b)[:10] for k,b in allb.items()}
            assert np.max(abs(v['full']-u.ridge.values[:10]))<1e-12
            rows.append(pd.DataFrame(dict(market=t.m,month=t.mo,position=np.arange(1,11),**v)))
    save(fits,'ablation_fit');pack(pd.concat(rows),'ablation_pred')
def test():
    db,_=panel();rows=[]
    for (m,mo),g in unpack('ablation_pred').groupby(['market','month']):
        t=db[m,mo]
        if not t.fit or t.V[:10].sum()<8:continue
        for k in ['full','fixed','no2','tech']:
            x=g.sort_values('position')[k].values;y=t.y[:10];order=np.argsort(-x,kind='stable')
            complete=t.V[:10].all()
            ids=order[:2];delta=y[ids].mean()-y[:2].mean() if complete else np.nan
            rows.append(dict(market=m,month=mo,model=k,change=int(set(ids)!={0,1}) if complete else np.nan,
                             ic=rho(x,y) if complete else np.nan,flipped=int(order[0]!=0) if complete else np.nan,
                             gain=delta,mse=np.nanmean((x-(y-t.y[t.V].mean()))**2)))
    save(rows,'ablation')
    f=pd.DataFrame(rows).groupby(['market','model'])
    z=f[['ic','gain','mse']].mean().join(f.change.count().rename('n')).join(f[['change','flipped']].sum())
    print(z.to_string());save(z.reset_index(),'ablation_summary')
    mats={m:carica(m) for m in ['EU','TR']}
    pred={(m,d[:7]):p.sort_values('position').reset_index(drop=True) for (m,d),p in unpack('pred').groupby(D)}
    records=[];exc=[]
    for mo in sorted([q for m,q in pred if m=='EU']):
        a=db['EU',mo];b=db['TR',mo]
        if pd.isna(a.end) or pd.isna(b.end):continue
        left=max(a.dt,b.dt);right=min(a.end,b.end)
        assert left<right and a.dt!=b.dt
        def pool(t):
            q=mats[t.m];idx=pd.DatetimeIndex(q['dates']).get_indexer([left,right])
            d=t.g[['ticker','isin','position']].copy()
            d['estimate']=pred[t.m,mo].ridge
            d['real']=np.nan
            if idx.min()>=0:
                jj=pd.Index(q['names']).get_indexer(t.ix);assert jj.min()>=0
                x=q['open'][np.ix_(idx,jj)];v=q['volume'][np.ix_(idx,jj)]
                good=((x>0)&(v>0)&np.isfinite(x)&np.isfinite(v)).all(axis=0)
                d.loc[good,'real']=x[1,good]/x[0,good]-1
            return d.loc[~d['isin'].duplicated(keep=False)].dropna(subset=['isin'])
        f=pool(a).merge(pool(b),on='isin',suffixes=('_EU','_TR'),validate='1:1')
        n=len(f);f=f.dropna()
        exc.append(dict(month=mo,start=left,end=right,common=n,valid=len(f)))
        if len(f)<10:continue
        for target in ['EU','TR']:
            y=centered(f['real_'+target].values)
            for m in ['EU','TR']:
                x=centered(f['estimate_'+m].values)
                records.append(dict(market=m,target=target,month=mo,start=left,end=right,n=len(f),
                                    error=np.mean((x-y)**2),zero=np.mean(y*y),ic=rho(x,y),orig=rho(-f['position_'+m],y),
                                    difference=np.mean(abs(f.real_EU-f.real_TR))))
    save(exc,'shared_coverage');save(records,'shared_overlap')
    r=pd.DataFrame(records)
    if len(r):
        g=r.groupby(['market','target']);v=g[['n','error','zero','ic','orig','difference']].mean().join(g.size().rename('months'))
        v['r2']=1-v.error/v.zero;print(v.to_string());save(v.reset_index(),'shared_summary')
if __name__=='__main__': {'predict':predict,'test':test}[sys.argv[1]]()
