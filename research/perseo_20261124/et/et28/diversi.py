from core import *
from scipy.special import softmax
from itertools import product
from functools import lru_cache
def stack(f):
    return np.column_stack(f)
@lru_cache(maxsize=3)
def setup(m):
    u,b,t,d=native(m); q=u.c.q.copy()
    days=u.c.days; months=days.to_period('M')
    rose=pd.read_csv(P/'sviluppo/risultati/t00_rosa.csv',parse_dates=['date','prior','rank_known','plan_known'])
    rose=rose[(rose.market==m)&(rose.date>=et.BEGIN)&(rose.date<et.END)].copy()
    assert (rose[['prior','rank_known','plan_known']].lt(rose.date,axis=0)).all().all()
    cols=['date','ticker','market','cluster','family']
    clus=pd.read_csv(P/'studio/risultati/p01_caratteristiche.csv.gz',usecols=cols,parse_dates=['date'])
    rose=rose.merge(clus,on=['market','date','ticker'],how='left',suffixes=['','_p'],validate='one_to_one')
    fam=dict(zip(clus.loc[clus.market==m,'ticker'],clus.loc[clus.market==m,'family']))
    fam.update(dict(zip(rose.ticker,rose.family)))
    old=list(q['tickers'][:-2]); added=sorted(set(rose.ticker)-set(old))
    names=old+added+list(q['tickers'][-2:]);cash=len(names)-2
    fromdata=np.load(P/'et20/dati'/f'{m}.npz')
    cols=pd.Index(fromdata['names']).get_indexer(names[:-2])
    ix=pd.DatetimeIndex(fromdata['dates']).get_indexer(days)
    assert min(ix)>=0 and min(cols)>=0 and np.all(np.diff(ix)==1)
    def array(key):
        return fromdata[key][np.ix_(ix,cols)]
    op=array('open');close=array('close');low=array('low')
    observed=(op>0)&np.isfinite(op);seen=(low>0)&np.isfinite(low)
    assert np.array_equal(observed[:,:len(old)],q['observed'][:,:-2])
    op=pd.DataFrame(op).ffill().fillna(1.).to_numpy()
    cc=pd.DataFrame(close).ffill().fillna(1.).to_numpy()
    pc=np.vstack([np.ones(cash),cc[:-1]])
    gap=np.where(observed&(pc!=1.),op/pc-1,0.)
    def expand(v,x):return stack([v[:,:-2],x[:,len(old):],v[:,-2:]])
    for k,x in dict(O=op,PC=pc,C=cc,L=low,observed=observed,low_observed=seen,gap=gap,UH=seen&False,SA=seen&False).items():
        q[k]=expand(q[k],x)
    q['tickers']=np.array(names)
    for k in ['d1','d2']:
        q[k]=np.where(q[k]>=len(old),q[k]+len(added),q[k])
    assert (q['alt']==-1).all()
    log=np.log(pd.DataFrame(close).where(close>0))
    def lag(x):return x.shift().to_numpy()
    sig=lag(log.diff().rolling(63,min_periods=50).std())
    sig[:,:len(old)]=u.c.sig
    def slope(n):
        tt=np.arange(n)-(n-1)/2
        return lag(sum(x*log.shift(n-1-j) for j,x in enumerate(tt))/(tt@tt))
    a=lag(log-log.rolling(63,min_periods=50).max());j=names.index(u.c.bm)
    scale=np.where(sig>0,sig,np.nan)
    f=np.stack(np.broadcast_arrays(np.log(scale),u.c.ma.astype(float),slope(5)/scale,(slope(5)-slope(21))/scale,
                  a/scale,lag(log.diff().rolling(10,min_periods=8).std())/scale,lag(log.diff(5))[:,j:j+1],a[:,j:j+1]),axis=-1)
    param=pd.read_csv(et.R/'D2_parametri.csv',float_precision='round_trip')
    score=np.full_like(sig,np.nan)
    for mo,h in param.groupby('month'):
        r=months==pd.Period(mo,'M')
        B=h[['down','flat','up']].values
        assert list(h.feature[1:])==et.PRE
        x=(f[r]-h.center.values[1:])/h.scale.values[1:]
        pr=softmax(B[0]+np.where(np.isfinite(x),np.clip(x,-4,4),0.)@B[1:],axis=-1)
        score[r]=pr[:,:,0]-pr[:,:,2]
    score[~(sig>0)]=np.nan
    np.testing.assert_allclose(score[u.c.start:,:len(old)],u.score[u.c.start:],rtol=0,atol=1e-10,equal_nan=True)
    dist=np.full_like(q['O'],.055)
    dist[u.c.start:,:-2]=np.where((~u.c.ma & np.isfinite(sig) & ~(score>=.1))[u.c.start:],np.clip(sig[u.c.start:]*3,.055,.12),.055)
    cl=pd.DataFrame(q['C']).where(q['low_observed'])
    prev=cl.shift().values
    width=np.clip(2*np.sqrt(5)*np.log(cl).diff().rolling(21,min_periods=18).std().shift().values,.08,.18)
    rec=(cl>cl.shift(5)).shift(1,fill_value=False).values&(prev>cl.shift(2).rolling(10).max().values)
    ordered=[];xs=[];meta=[];acorr=[]
    # Only the current monthly list at its dated event. Do not rank using an outcome.
    for day,h in rose.groupby('date'):
        k=days.get_loc(day)
        assert q['events'][k]
        pref=u.ids[k].tolist()
        assert set(h[h.slot.notna()].ticker)=={names[j] for j in pref},(day,m,pref,h[h.slot.notna()].ticker)
        if u.wa[k]<.5:pref=pref[::-1]
        cand=h[h.in10].sort_values('position').ticker.tolist()
        assert len(cand)==10
        idx=[names.index(a) for a in cand]
        returns=log.diff().values[k-63:k]
        rt=returns[:,idx];rp=returns[:,pref]
        def avg(z):return np.nanmean(z,axis=0)
        def vol(z):return np.nanstd(z,axis=0,ddof=1)
        def corr(z):
            return np.corrcoef(np.where(np.isfinite(z),z,0.),rowvar=False)
        co=corr(rt);mom=np.nansum(rt,axis=0);pairmom=np.nansum(rp,axis=0)
        xs.append([pairmom[0]-pairmom[1],pairmom.mean()-mom.mean(),vol(rp).mean(),corr(rp)[0,1],
                   np.nanmean(co[np.triu_indices(10,1)]),np.mean(mom>0),np.std(mom)])
        hcluster=h.set_index('ticker').cluster.dropna().to_dict()
        ordered.append((k,[names.index(a) for a in cand],hcluster))
        meta.append(dict(market=m,date=day,rank_known=h.rank_known.max(),fallback=bool(h.archive_fallback.any()),
          coverage=h.cluster.notna().sum(),available=len(h),missing63=int((~np.isfinite(rt)).sum())))
    start=u.c.start
    assert len(ordered)==58
    blocks=[];mi=-1
    ev=np.flatnonzero(q['events'] & (days>=et.BEGIN) & (days<et.END))
    for k,end in zip(ev,np.r_[ev[1:],len(days)]):
        if mi+1<len(ordered) and ordered[mi+1][0]==k:mi+=1
        assert mi>=0 and months[ordered[mi][0]]==months[k]
        _,cand,cluster=ordered[mi]
        pref=u.ids[k].tolist(); w=max(u.wa[k],1-u.wa[k])
        if u.wa[k]<.5:pref=pref[::-1]
        assert max(pref)<len(old)
        def choose(exclude):
            li=pref.copy()
            for a in cand:
                if a in li or fam.get(names[a],names[a]) in [fam.get(names[z],names[z]) for z in li]:continue
                if exclude and (names[a] not in cluster or cluster[names[a]] in [cluster.get(names[z]) for z in li]):continue
                li.append(a)
                if len(li)==10:break
            return li
        li=choose(False)
        r=log.diff().values[k-63:k,li]
        cov=ledoit_wolf(np.where(np.isfinite(r),r,0.))[0]
        cor=cov/np.sqrt(np.outer(np.diag(cov),np.diag(cov)))
        assert np.isfinite(cor).all()
        blocks.append(NS(k=k,end=end,li=li,extra=choose(True),w=w,mi=mi,cor=cor,cov=cov))
    return NS(m=m,days=days,q=q,cash=cash,n=len(days),start=start,bm=u.c.bm,sig=sig,dist=dist,prev=prev,
       recover=rec,width=width,factor=u.factor,orig=u,blocks=blocks,x=np.array(xs),meta=meta,
       original=expand(t,np.zeros_like(sig)),original_ids=np.where(u.ids>=len(old),cash,u.ids))
def weights(n,w,flat=False):
    a=np.ones(n)/n
    if n>=2 and not flat:a[:2]=[2*w/n,2*(1-w)/n]
    return a
def variance(c):
    ks=[];rr=[]
    for b in c.blocks:
        if len(ks)!=b.mi: continue
        def value(n):
            w=weights(n,b.w)
            return w@b.cov[:n,:n]@w
        z=[value(n) for n in range(1,len(b.li)+1)]
        ks.append(np.argmin(z)+1)
    return np.array(ks)
def tape(c,ks,flat=False,exclude=False):
    u=c.orig; ids=np.full((c.n,10),c.cash,int);ids[:,:2]=c.original_ids
    raw=np.zeros_like(c.q['O']);details=[]
    for b in c.blocks:
        li=b.extra if exclude else b.li
        n=min(len(li),ks[b.mi]);li=li[:n]
        ids[b.k:b.end]=c.cash;ids[b.k:b.end,:n]=li
        w=weights(n,b.w,flat)
        raw[b.k:b.end,li]=w
        ix=[b.li.index(v) for v in li if v in b.li]
        corr=1/(w@b.cor[np.ix_(ix,ix)]@w) if len(ix)==n else np.nan
        details.append(dict(date=c.days[b.k],mi=b.mi,requested=ks[b.mi],n=n,eff=1/(w@w),cor_eff=corr,
            basket='|'.join(c.q['tickers'][li]),weights='|'.join(f'{v:.7g}' for v in w)))
    # Last date is valuation only. Reset on a change of membership, or review every fifth session.
    ctx=copy.copy(c);ctx.ids=ids;ctx.c=NS(tape=raw,start=c.start)
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(c.n)%5==0)
    z=et.trail(ctx,True);active=raw*(~(z.visible&z.state))
    one=((active>0).sum(1)==1)&((raw>0).sum(1)>1)
    active[one]=np.minimum(.5,active[one])
    active*=c.factor[:,None]
    active[:,c.cash]=1-active.sum(1)
    k=c.blocks[0].k
    active[:k]=c.original[:k]
    active[-1]=c.original[-1]
    assert active.min()>-1e-10 and np.max(abs(active.sum(1)-1))<1e-10
    if not flat and np.all(ks==2):
        np.testing.assert_allclose(c.original,active,atol=1e-12)
    return active,details
def trial(c,ks,sc='base',flat=False,exclude=False):
    t,details=tape(c,ks,flat,exclude)
    x=simulate(c,t,c.dist,sc)
    return x,details
def check(m):
    c=setup(m);x,a=trial(c,np.full(58,2))
    u,b,t,d=native(m);y=simulate(u.c,t,d)
    assert max(abs(x.nav-y.nav))<1.e-6
    pd.testing.assert_frame_equal(fills(x),fills(y),rtol=0,atol=1.e-7)
    print(m,len(c.blocks),c.x.shape,'missing',np.isnan(c.x).sum(),'diff',max(abs(x.nav-y.nav)),flush=True)
if __name__=='__main__':
    for m in M:check(m)
