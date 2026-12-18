from learn import *
bs=['base','trend','previous','impulse','efficiency','range','volatility','model']
def ratio(a,b):return a/b if b else np.nan
def measure(m):
    d=inputs(m);day=d['day'];T,N=d['mask'].shape
    locked=pd.read_csv(O/'lock.csv').set_index(['m','horizon'])
    alerts=np.load(O/(m+'_alerts.npz'));rows=[];events=[]
    for h in H:
        end,y,ok=target(d,h);state=empty();alar=alerts[str(h)]
        digest=hashlib.sha256();tot={}
        for t in range(T):
            l=t-end-1
            if l>=0:update(state,d,y,ok,l)
            j=d['rows'][t]
            if not len(j):continue
            pp=predict(state,d,t)
            digest.update(pp.tobytes())
            if day[t]<'2024':continue
            cand=(d['risk'][t,j,None]&bits)>0
            use=cand&ok[t,j,None]
            truth=(y[t,j,None]&bits)>0
            a=(alar[t,j,None]&bits)>0
            assert np.array_equal(a.sum(0),(cand.sum(0)+9)//10)
            counts=np.stack([cand,use,use&truth,a,use&a,use&a&truth]).sum(axis=1)
            err=(((pp-truth[None])**2)*use[None]).sum(1)
            month=day[t][:7]
            tot.setdefault(month,np.zeros((14,13)))
            tot[month]+=np.vstack([counts,err])
        assert digest.hexdigest()==locked.loc[(m,h),'sha256']
        for month,arr in tot.items():
            for tag,v in zip(tags,arr.T):
                rows.append([m,h,month,tag,*v[:6].astype(int),*[ratio(z,v[1]) for z in v[6:]]])
        if h in [5,610]:
            good=(d['fam']>=0)&d['valid']
            verified=d['start']*good*prior(good,1)*prior(good,2)
            origins=np.where(ok&(day[:,None]>='2024'),d['risk'],0)
            for k,tag in enumerate(tags):
                bit=1<<k
                i,j=np.nonzero(((verified&bit)>0)&(day[:,None]>='2024'))
                lead=np.zeros(len(i),int);can=np.zeros(len(i),bool)
                for a in range(1 if h==5 else 6,end+1):
                    usable=(origins[i-a,j]&bit)>0
                    can|=usable;lead[usable&((alar[i-a,j]&bit)>0)]=a
                events.append([m,h,tag,len(i),can.sum(),(lead>0).sum(),ratio((lead>0).sum(),can.sum()),np.median(lead[lead>0]) if lead.any() else np.nan])
        print(m,h,flush=True)
    t=pd.DataFrame(rows,columns=['m','h','month','tag','issued','n','pos','flags','alert','tp']+bs)
    save(t,'monthly_'+m)
    return t,events
def summary(t,cols):
    rows=[]
    for key,v in t.groupby(cols):
        n,p,a,tp=v[['n','pos','alert','tp']].sum()
        rows.append([*key,v.issued.sum(),n,p,v['flags'].sum(),a,tp,a-tp,ratio(p,n),ratio(tp,a),ratio(tp,p),ratio(a-tp,n-p),v.model.count(),*v[bs].mean()])
    return pd.DataFrame(rows,columns=cols+'issued n pos flags alert tp fp rate precision recall fpr months'.split()+bs)
def bands(t):
    rng=np.random.default_rng(148);out=[]
    for l in [3,6,12]:
        idx=((rng.integers(34,size=(12000,(33+l)//l,1))+np.arange(l))%34).reshape(12000,-1)[:,:34]
        w=np.array([np.bincount(i,minlength=34) for i in idx])
        for m,g in t[t.h==5].groupby('m'):
            x=pd.concat({c:g.pivot(index='month',columns='tag',values=c)-g.pivot(index='month',columns='tag',values='model') for c in ['base','trend']},axis=1)
            assert x.shape==(34,26)
            n=x.count().values;mu=x.mean().values
            den=w@x.notna().values.astype(float)
            with np.errstate(invalid='ignore'):boot=(w@x.fillna(0).values)/den
            keep=n>=24
            ok=np.isfinite(boot[:,keep]).all(axis=1)
            sd=boot[ok][:,keep].std(axis=0,ddof=1)
            assert min(sd)>0
            q=np.quantile(np.max(abs((boot[ok][:,keep]-mu[keep])/sd),axis=1),.95)
            half=np.full(len(n),np.nan);half[keep]=sd*q
            for i,(c,k) in enumerate(x):out.append([m,c,k,l,n[i],mu[i],mu[i]-half[i],mu[i]+half[i],12000-ok.sum()])
    save(pd.DataFrame(out,columns='m control tag block months delta low high omitted'.split()),'bands')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:r=list(pool.map(measure,markets))
    t=pd.concat([x for x,y in r]);t['year']=t.month.str[:4]
    save(summary(t,['m','h','tag']),'results')
    save(summary(t[t.h.isin([5,610])],['m','h','year','tag']),'annual')
    save(pd.DataFrame(sum([y for x,y in r],[]),columns='m h tag verified available warned recall median_lead'.split()),'distinct')
    bands(t)
