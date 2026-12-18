from online import *
def price(g,k):
    if k in [5,6,7]:return abs(g)<=.01
    if k==3:return g>=.04
    if k==11:return g<=-.04
    return g>0 if k<5 else g<0
def measure(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    panel=np.load(P/(m+'_panel.npz'));gain=panel['gain'];ph=panel['phases']
    _,y,ok=target(d,5);_,later,lateok=target(d,610)
    al=np.load(P/(m+'_archive.npz'))['alarms']
    scores=np.load(P/(m+'_scores.npy'),mmap_mode='r')
    assert hashlib.sha256(scores).hexdigest()==pd.read_csv(P/'lock.csv').set_index('m').loc[m,'sha_scores']
    rows=[];stages=[];distinct=[]
    a,b=np.nonzero(d['risk'])
    for k,(bit,tag) in enumerate(zip(bits,tags)):
        good=(d['fam']>=0)&d['valid'];origins=np.where(ok&(day[:,None]>='2024'),d['risk'],0)
        i,j=np.nonzero(((d['start']&bit)>0)&good&prior(good,1)&prior(good,2)&(day[:,None]>='2024'))
        lead=np.zeros((len(i),len(policies)),int);can=np.zeros(len(i),bool);freq=np.zeros_like(lead)
        for t in range(1,6):
            use=(origins[i-t,j]&bit)>0;can|=use
            hit=use[:,None]&((al[i-t,j]&bit)>0)
            lead[hit]=t;freq+=hit
        for c,name in enumerate(policies):
            v=lead[:,c];n=(v>0).sum()
            distinct.append([m,tag,name,len(i),can.sum(),n,n/can.sum(),np.median(v[v>0]) if n else np.nan,freq[:,c].sum()-n])
        for stage in range(4):
            i,j=np.nonzero(((ph[:,:,stage]&bit)>0)&(day[:,None]>='2024'))
            z=gain[i,j];u=z[np.isfinite(z)]
            stages.append([m,tag,stage,len(i),len(u),price(u,k).mean() if len(u) else np.nan,u.mean() if len(u) else np.nan])
        ix=np.flatnonzero(((d['risk'][a,b]&bit)>0)&(day[a]>='2024'))
        mo=day[a[ix]].astype('U7')
        for month in np.unique(mo):
            idx=ix[mo==month];i=a[idx];j=b[idx]
            labels=(y[i,j]&bit)>0;valid=ok[i,j];g=gain[i,j]
            late=(later[i,j]&bit)>0;lok=lateok[i,j]
            event=price(g,k);f=np.isfinite(g)
            alerts=(al[i,j]&bit)>0
            assert np.all(alerts[:,:10].sum(0)==alerts[:,0].sum())
            scores0=scores[idx,:,k].astype(float)
            err=((scores0[valid]-labels[valid,None])**2).mean(axis=0)
            for q,name in enumerate(policies+['all']):
                flag=alerts[:,q] if q<len(policies) else np.ones(len(i),bool)
                use=valid&flag;fin=f&flag;pos=use&labels
                rows.append([m,month,tag,name,len(i),valid.sum(),(labels&valid).sum(),flag.sum(),use.sum(),pos.sum(),(use&~labels).sum(),fin.sum(),(event&fin).sum(),(pos&event&fin).sum(),np.nansum(g[fin],dtype=float),(flag&lok).sum(),(flag&lok&late).sum(),err[q] if q<10 else np.nan])
    x=pd.DataFrame(rows,columns='m month tag model issued n positives flags alerts tp fp priced correct joint ret_sum later_n later_hit brier'.split())
    write(x,'monthly_'+m)
    return x,stages,distinct
def aggregate(x,keys):
    h=x.groupby(keys)
    v=h.sum(numeric_only=True).drop(columns='brier')
    v['brier']=h.brier.mean()
    for c,u,w in [('precision','tp','alerts'),('recall','tp','positives'),('coverage','alerts','n'),('price_rate','correct','priced'),('both','joint','priced'),('ret','ret_sum','priced'),('late','later_hit','later_n')]:
        v[c]=v[u]/v[w].replace(0,np.nan)
    return v.reset_index()
def bands(x):
    rng=np.random.default_rng(149);out=[]
    for l in [3,6,12]:
        idx=((rng.integers(34,size=(12000,(33+l)//l,1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.array([np.bincount(i,minlength=34) for i in idx])
        for m,g in x.groupby('m'):
            diff={}
            g=g.assign(prec=g.tp/g.alerts,both=g.joint/g.priced)
            t=g.pivot(index=['month','tag'],columns='model',values='prec')
            for c in ['knn','nb','trees','sgd','full']:
                v=(t[c]-t.ref).unstack()
                diff[c,'mean']=v.mean(axis=1)
                for k in ['R1','R4','D4']:diff[c,k]=v[k]
            t=g.pivot(index=['month','tag'],columns='model',values='both')
            diff['full','joint']=(t.full-t.ref).unstack().mean(axis=1)
            u=pd.DataFrame(diff)
            assert u.shape==(34,21)
            n=u.count().values;mu=u.mean().values
            den=w@u.notna().values.astype(float)
            with np.errstate(invalid='ignore'):boot=(w@u.fillna(0).values)/den
            keep=n>=24
            ok=np.isfinite(boot[:,keep]).all(axis=1)
            sd=boot[ok][:,keep].std(axis=0,ddof=1)
            assert min(sd)>0
            half=np.full(len(n),np.nan)
            half[keep]=sd*np.quantile(np.max(abs((boot[ok][:,keep]-mu[keep])/sd),axis=1),.95)
            for i,(c,k) in enumerate(u):out.append([m,c,k,l,n[i],mu[i],mu[i]-half[i],mu[i]+half[i],12000-ok.sum()])
    write(pd.DataFrame(out,columns='m model tag block months delta low high omitted'.split()),'bands')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(measure,markets))
    x=pd.concat([z for z,s,d in r]);x['year']=x.month.str[:4]
    st=pd.DataFrame(sum([s for z,s,d in r],[]),columns='m tag stage n priced correct_rate mean_gain'.split())
    ds=pd.DataFrame(sum([d for z,s,d in r],[]),columns='m tag model verified available warned event_recall median_lead repeated'.split())
    write(st,'stages');write(ds,'distinct')
    results=aggregate(x,['m','tag','model'])
    write(results,'results')
    write(aggregate(x,['m','year','tag','model']),'annual')
    write(aggregate(x,['m','model']),'pooled')
    write(results.groupby(['m','model'])[['precision','recall','coverage','price_rate','both','late','brier']].mean().reset_index(),'macro')
    bands(x)
