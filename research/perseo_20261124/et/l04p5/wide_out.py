"""L04P5. Future blocks accessed for scoring after lock."""
from wide5 import *
from scipy.stats import rankdata
subprocess.run("sha256sum --quiet -c p5/wide.sha256".split(),check=True)
def auc(y,x):
    n=y.sum();N=len(y)
    return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*(N-n)) if 0<n<N else np.nan
def stats(y,p):
    hit=p>=.5
    return dict(n=len(p),changed=y.sum(),brier=np.mean((p-y)**2),auc=auc(y,p),pred=p.mean(),alarms=hit.sum(),tp=(hit&y).sum(),fp=(hit&~y).sum(),fn=(~hit&y).sum(),tn=(~hit&~y).sum())
def bands(d):
    res=dict(diff=d.mean());ok=d.mean()<0
    for yr in [0,1,2]:
        v=d[np.arange(34)//12!=yr].mean();res['omit'+str(24+yr)]=v;ok=ok and v<0
    rng=np.random.default_rng(24505)
    for L in [3,6]:
        ix=(rng.integers(0,34,size=(10000,(33+L)//L,1))+np.arange(L))%34
        z=d[ix.reshape(10000,-1)[:,:34]].mean(1)
        lo,hi=np.quantile(z,[.025/2,1-.025/2])
        res['lo'+str(L)]=lo;res['hi'+str(L)]=hi;ok=ok and hi<0
    res['passes']=ok
    return res
detail=[];metrics=[];contrasts=[];subset=[];annual=[]
for m in ['TR','USA','EU']:
    q=dict(np.load('privP/'+m+'_data.npz'));c=q['c'];v=q['v']
    pack=dict(np.load(out/(m+'.npz')));raw=pack['raw'];idx=pack['ptr'];prob=pack['prob']
    dates=pd.read_csv('s3/time'+m+'.csv').date.values
    obs=[]
    for j,d in enumerate(q['cut']):
        use=pack['members'][idx[j]:idx[j+1]];r0,cur,th,br=raw[j,:4]
        r,b,n,ok=future(c,v,d,use)
        a=returns(c[d-21:d,use[ok]],v[d-21:d,use[ok]])
        alt=rho(unit(a)[0]);bb=(np.nansum(a,0)>0).mean()
        obs.append([r,b,n,alt,bb])
        if j<21:continue
        detail.append(dict(m=m,date=dates[j],exit_day=d+19,panel=q['ptr'][j+1]-q['ptr'][j],n=len(use),kept=n,rho=cur,threshold=th,after=r,breadth=br,after_b=b,
             synced=int(cur>=th),changed=int((cur>=th)!=(r>=th)),turn=int((br>=.5)!=(b>=.5)),p_sync=prob[j-21,0,5],p_turn=prob[j-21,1,5]))
    r,b,n,alt,bb=np.array(obs).T
    log=pd.read_csv('wide/predictions.csv')
    for stage,target in enumerate(['sync','direction']):
        h=raw[:,2] if not stage else .5
        now=raw[:,1 if not stage else 3]-h
        final=(r if not stage else b)-h
        change=(now>=0)!=(final>=0)
        trace=log[(log.m==m)&(log.target==stage)]
        for row in trace.itertuples():
            allowed=q['cut']+19<row.cut
            assert allowed.sum()==row.n_train and change[allowed].sum()==row.changes
        truth=change[21:];Y=prob[:,stage,:]
        for j,k in enumerate(models+['Never']):
            p=Y[:,j] if j<6 else np.zeros(len(Y))
            metrics.append(dict(m=m,target=target,method=k,**stats(truth,p)))
            if k in ['B','F']:
                contrasts.append(dict(m=m,target=target,base=k,**bands((Y[:,5]-truth)**2-(p-truth)**2)))
            if k in ('G','B','F'):
                for yr in range(3):
                    take=np.arange(34)//12==yr
                    annual.append(dict(m=m,target=target,method=k,year=2024+yr,**stats(truth[take],p[take])))
                same=(((alt if not stage else bb)-h>=0)!=(final>=0))[21:]
                for nm,yy,keep in [('same',same,np.ones(34,bool)),('far',truth,(abs(now[21:])>=.03)&(abs(final[21:])>=.03)),
                   ('coverage90',truth,n[21:]>=.9*np.diff(idx)[21:]),('low',truth,now[21:]<0),('high',truth,now[21:]>=0)]:
                    if keep.any():subset.append(dict(m=m,target=target,method=k,scope=nm,**stats(yy[keep],p[keep])))
for name,rows in [('outcomes',detail),('regimes',metrics),('contrasts',contrasts),('reg_sensitivity',subset),('reg_annual',annual)]:
    pd.DataFrame(rows).to_csv('wide/'+name+'.csv',index=False,float_format='%.11g')
print('REGIME_OK')

