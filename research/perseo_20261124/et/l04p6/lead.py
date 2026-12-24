"""Evaluate forecasts only after the time-stamped lock."""
from forecast import *
from scipy.stats import rankdata
for f in ['locked','input','test']:subprocess.run(['sha256sum','--quiet','-c','p6/'+f+'.sha256'],check=True)
def bands(delta,K):
    rec={'delta':np.nanmean(delta)};ok=rec['delta']<0
    for yr in range(3):
        q=delta[np.arange(34)//12!=yr];r=np.nanmean(q)
        rec['omit'+str(24+yr)]=r;ok=ok and r<0
    for l in (3,6):
        rng=np.random.default_rng(24600+l)
        ix=(rng.integers(0,34,size=(10000,(33+l)//l,1))+np.arange(l))%34
        z=delta[ix.reshape(10000,-1)[:,:34]]
        n=np.isfinite(z).sum(1);good=n>0;v=np.nansum(z,axis=1)[good]/n[good]
        a,b=np.quantile(v,[.025/K,1-.025/K])
        rec.update({'lo'+str(l):a,'hi'+str(l):b,'na'+str(l):sum(~good)})
        ok=ok and b<0 and good.sum()>9900
    return dict(**rec,robust=ok)
def rates(Y,a):
    yy=Y[a];return dict(n=len(yy),**{'hits'+str(t):int(yy[:,i].sum()) for i,t in enumerate([5,10,20])})
def evaluate(y,p):
    z=p>=.5;n=y.sum();N=len(y);auc=(rankdata(p)[y].sum()-n*(n+1)/2)/(n*(N-n)) if 0<n<N else np.nan
    return dict(n=N,turns=n,brier=np.mean((p-y)**2),tp=sum(z&y),fp=sum(z&~y),fn=sum(~z&y),auc=auc)
results=[];events=[];forecast=[];comparison=[];annual=[];strata=[]
for m in areas:
    q=dict(np.load('privP/'+m+'_data.npz'));a=dict(np.load('priv6/'+m+'.npz'))
    dates=pd.read_csv('s3/time'+m+'.csv').date.values[21:]
    after=[]
    for j,d in enumerate(q['cut']):
        sl=slice(*a['ptr'][j:j+2])
        after.append([observed(q['c'],q['v'],d,a['ids'][sl],a['group'][sl],h) for h in [5,10,20]])
    after=np.array(after)
    before=np.c_[a['base'][:,2],a['rows'][:,:,6]]
    turn=(after>=.5)!=(before[:,None,:]>=.5)
    assert np.isfinite(after[:,:,0]).all()
    y=turn[21:,2,0]
    prev=pd.read_csv('p5/outcomes.csv').query('m==@m')
    np.testing.assert_array_equal(y,prev.turn)
    tr=pd.read_csv('p6/pred_'+m+'.csv')
    for line in tr.itertuples():
        assert line.train_end<line.d and line.turns==turn[:line.train,2,0].sum()
    tr['turn']=y.astype(int);tr['before']=before[21:,0];tr['after']=after[21:,2,0]
    save(tr,'p6/months_'+m+'.csv')
    scores={}
    for col,name in enumerate(['F','B','C','L','Average','Last']):
        p=a['prob'][:,col];scores[name]=(p-y)**2
        forecast.append(dict(m=m,method=name,**evaluate(y,p)))
        for year in range(3):
            use=np.arange(34)//12==year
            annual.append(dict(m=m,method=name,year=2024+year,**evaluate(y[use],p[use])))
    for name in ('C','B','F','Average','Last'):
        comparison.append(dict(m=m,base=name,primary=int(name in ('C','B')),**bands(scores['L']-scores[name],2)))
    for i,ticker in enumerate(sym[m]):
        r=a['rows'][21:,i];old=before[21:,i+1]>=.5
        now=after[21:,:,i+1];valid=r[:,2].astype(bool)
        assert np.isfinite(now[valid]).all()
        X=turn[21:,:,i+1]
        on=valid&((r[:,8]>=.5)==old)
        signal=on&((r[:,5]>=.5)!=old)
        control=on&~signal
        c,p=a['external'][:,i].T
        assert np.array_equal(np.isfinite(p),valid)
        C=(c-X[:,2])**2;L=(p-X[:,2])**2
        comp=bands(L-C,9);s=rates(X,signal);b=rates(X,control)
        good=valid.sum()>=24 and s['n']>=5 and b['n']>=5 and s['hits20']*b['n']>b['hits20']*s['n'] and comp['robust']
        results.append(dict(m=m,ticker=ticker,valid=valid.sum(),median_size=np.median(r[valid,0]),**s,**{'base_'+k:v for k,v in b.items()},C=np.nanmean(C),L=np.nanmean(L),**comp,confirmed=good))
        for cat,use in [('down',old),('up',~old)]+[(str(year+2024),np.arange(34)//12==year) for year in range(3)]:
            strata.append(dict(m=m,ticker=ticker,side=cat,**rates(X,signal&use),**{'base_'+k:v for k,v in rates(X,control&use).items()}))
        for h in np.flatnonzero(valid):
            events.append(dict(m=m,ticker=ticker,date=dates[h],start='up' if old[h] else 'down',signal=int(signal[h]),control=int(control[h]),changed5=int(X[h,0]),changed10=int(X[h,1]),changed20=int(X[h,2]),C=c[h],L=p[h]))
for name,rows in [('leaders',results),('regimes',forecast),('contrasts',comparison),('reg_annual',annual),('strata',strata)]:save(rows,'p6/'+name+'.csv')
for m in areas:save([r for r in events if r['m']==m],'p6/events_'+m+'.csv')
print('LEAD_OK')

