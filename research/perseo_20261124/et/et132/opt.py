"""ET133. Local L07 reranking from two regularized objectives. No allocation."""
from measure import *
from freeze import data,design,feat
from build import plans
from scipy.special import expit,logsumexp
from scipy.optimize import minimize
B=D/'b'
extra=['P','S','M','R']
def fit(past):
    if len(past)<6:return {k:np.zeros(7) for k in ['P','S']}
    terms=[]
    for end,X,o,r,y in past:
        i,j=np.where(y[:,None]&~y[None,:])
        d=np.zeros(len(y));d[r<=10]=disc[r[r<=10]-1]
        w=np.abs(d[i]-d[j])
        if not w.sum():w[:]=1.
        terms.append((X[i]-X[j],o[i]-o[j],w/w.sum()))
    dx,do,we=[np.concatenate(v) for v in zip(*terms)]
    we=we/len(past)
    def pair(b):
        t=dx@b+do
        return np.logaddexp(0,-t)@we+.5*(b@b), b-dx.T@(expit(-t)*we)
    def group(b):
        value=0.;grad=np.zeros_like(b)
        for end,X,o,r,y in past:
            s=X@b+o
            ln=logsumexp(s)
            value+=ln-s[y].mean()
            grad+=X.T@(np.exp(s-ln)-y/y.sum())
        return value/len(past)+.5*b@b,grad/len(past)+b
    co={}
    for k,obj in [('P',pair),('S',group)]:
        sol=minimize(obj,np.zeros(7),jac=True,method='BFGS',options={'gtol':1e-10})
        assert np.max(np.abs(sol.jac))<1e-7
        co[k]=sol.x
    return co
def lock133():
    a=panel();y=history()
    assert a[ID].equals(y[ID])
    control=rd(L/'orders.csv.gz').set_index('row')
    old=rd('et131/lock/clock.csv').set_index(key)
    cal=plans()
    log=[];fits=[];out=[]
    for m in M:
        d=data(m);available=[];past=[]
        for q,tr in a[a.market==m].groupby('cut'):
            queue=[]
            for dt,row,x,o,r in available:
                t=y.iloc[row]
                if not (t.complete.all() and t.end.nunique()==1 and t.end.iat[0]<q):
                    queue.append((dt,row,x,o,r));continue
                end=t.end.iat[0]
                assert dt<end<q
                v=t.valid.to_numpy();target=t.up.to_numpy()[v]
                if target.any() and not target.all():past.append((end,x[v],o[v],r[v],target))
            available=queue
            coef=fit(past)
            last=max([t[0] for t in past],default='')
            assert last<q
            for name,b in coef.items():
                fits.append(dict(market=m,cut=q,model=name,months=len(past),last=last,**dict(zip(feat+['orig'],b))))
            for dt,s in tr.groupby('date'):
                full,meta=design(s,d)
                assert meta['xhash']==old.loc[(m,dt),'xhash']
                g=s[s.ok&s.rep]
                raw=full[s[s.ok].rep.to_numpy()]
                ids=g.row.to_numpy()
                h=control.loc[ids];r=h.ET90.to_numpy();rank=h.ORIG.to_numpy()
                idx=np.where(r<=20)[0]
                assert len(idx)==20
                prior=-np.log(rank[idx])
                x=np.c_[raw[idx],np.clip((prior-prior.mean())/prior.std(),-3,3)]
                o=-.25*np.log(r[idx])
                z={k:o+x@v for k,v in coef.items()}
                z.update(M=(z['P']+z['S'])/2,R=prior-np.log(r[idx]))
                result=dict(row=ids)
                for k,v in z.items():
                    new=r.copy();order20=np.lexsort((rank[idx],r[idx],-v))
                    new[idx[order20]]=np.arange(1,21)
                    assert np.array_equal(new<=20,r<=20) and np.array_equal(np.sort(new),np.arange(1,len(r)+1))
                    result[k]=new
                out.append(pd.DataFrame(result))
                known=cal.loc[(m,dt),'known']
                assert known<dt and meta['prev']<dt
                log.append(dict(market=m,date=dt,n=len(g),cut=q,last=last,prev=meta['prev'],known=known,late=known<meta['prev'],
                     xhash=meta['xhash'],design=digest(x.round(10)),ranks=digest(np.array([result[k] for k in extra],dtype='<i4'))))
                available.append((dt,ids[idx],x,o,r[idx]))
    v=pd.concat(out).sort_values('row')
    assert np.array_equal(v.row,control.index) and len(log)==174 and len(fits)==120
    save(log,B/'clock.csv');save(fits,B/'fit.csv')
    (B/'orders.csv.gz').write_bytes(gzip.compress(v.to_csv(index=False).encode(),mtime=0))
    print(len(v),len(log),len(fits),'late',sum(t['late'] for t in log))
def score133():
    a=joined();h=rd(B/'orders.csv.gz')
    assert np.array_equal(a.row,h.row)
    a=a.merge(h,on='row',validate='1:1')
    for k in extra:
        a['score_'+k]=-a[k]
        assert ((a[k]<=20)==(a.ET90<=20)).all() and (a.loc[a.ET90>20,k]==a.loc[a.ET90>20,'ET90']).all()
    df=measure(a,extra,B)
    old=rd(O/'monthly.csv')
    both=old.merge(df,on=['model','market','month'],validate='1:1')
    assert len(both)==len(old)
    for k in ('ndcg','auc','ap','up2','up5','up10','down10','pair'):
        np.testing.assert_allclose(both[k+'_x'],both[k+'_y'],rtol=0,atol=1.e-12,equal_nan=True)
    summarize(df,B)
    bands(df,[('M',k) for k in ['L07','ET90','VOL','ORIG','R']],B,133)
    clock=rd(B/'clock.csv');clock['month']=clock.date.str[:7]
    v=df[df.main & df.month.ge('2024')].merge(clock[['market','month','late']],validate='m:1')
    save(v[~v.late].groupby(['market','model'],as_index=False).agg(months=('month','size'),ndcg=('ndcg','mean'),up10=('up10','sum'),down10=('down10','sum')),B/'known.csv')
    hits=[]
    for (m,t),g in a.groupby(key):
        if not ((v.market==m)&(v.month==t[:7])).any():continue
        for k in extra:
            for n in (2,5,10):
                inside=g[k]<=n;oldinside=g.ET90<=n
                add=g[inside&~oldinside];drop=g[~inside&oldinside]
                assert len(add)==len(drop)
                hits.append(dict(market=m,month=t[:7],model=k,k=n,changes=len(add),added_up=add.up.sum(),
                   added_dn=add.dn.sum(),lost_up=drop.up.sum(),lost_dn=drop.dn.sum()))
    save(hits,B/'changes.csv')
if __name__=='__main__':
    assert sys.argv[1] in ('lock','score')
    (lock133 if sys.argv[1]=='lock' else score133)()
