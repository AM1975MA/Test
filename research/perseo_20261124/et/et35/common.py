"""ET35–39. D2, monthly panels from original portfolios, never traded from a future plan."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'et28'))
from core import *
from apprendi import boot
OUT=ROOT/'out'
OUT.mkdir(exist_ok=True)
MONTH=pd.period_range('2020-01','2026-10',freq='M').astype(str)
def save(x,f):
    pd.DataFrame(x).to_csv(OUT/(f+'.csv'),index=False,float_format='%.14g')
def get(f):
    return pd.read_csv(OUT/(f+'.csv'),float_precision='round_trip')
def prior(f):
    return pd.read_csv(P/'et32/out'/(f+'.csv'),float_precision='round_trip')
def trim(c,end):
    v=copy.copy(c);n=end+1
    v.n=n;v.days=c.days[:n]
    v.q={k:(x[:,:n] if k in ['d1','d2','weights','alt'] else x if k=='tickers' else x[:n]) for k,x in c.q.items()}
    v.dist=c.dist[:n]
    return v
@lru_cache(maxsize=3)
def load(m):
    u,b,t,d=native(m);c=copy.copy(u.c);c.m=m;c.u=u;c.n=u.n;c.cash=u.cash;c.names=c.q['tickers']
    c.unica=b;c.original=t;c.dist=d;c.row=np.arange(c.n)[:,None]
    c.ids=np.where((u.wa<.5)[:,None],u.ids[:,::-1],u.ids);c.v=np.maximum(u.wa,1-u.wa)
    c.ok=(c.ids[:,0]<c.cash)&(c.ids[:,1]<c.cash)
    assert np.array_equal(c.ok,c.ids[:,0]<c.cash)
    c.susp=np.where((c.row<c.start),u.std.visible,u.con.visible&u.con.state)[c.row,c.ids]
    c.ev=np.flatnonzero(c.q['events']&c.ok&(np.arange(c.n)<c.n-1))
    first=pd.Series(c.ev,index=c.days[c.ev].to_period('M')).groupby(level=0).first()
    assert np.array_equal(first.index.astype(str),MONTH)
    c.bound=np.r_[first.values,c.n-1];c.mi=np.clip(np.searchsorted(c.bound,np.arange(c.n),side='right')-1,0,81)
    c.cal=np.array([c.days.searchsorted(pd.Period(i,'M').start_time) for i in MONTH]+[c.n-1])
    c.unit=simulate(c,t,d);c.off=simulate(c,b,np.full_like(d,.055))
    assert np.max(abs(t-target(c,np.full(82,np.nan))))<1e-10
    return c
def target(c,weights,cash=False,style='full'):
    # NaN means the archived E14 allocation, including original pre-2022 rules.
    w=np.asarray(weights)[c.mi];special=(c.v==.5)|~c.ok
    w=np.where(special|np.isnan(w),1.-c.v,w)
    a=np.stack([1.-w,w],axis=1)
    if style not in ('raw','reserve'):
        a[c.susp]=0
        mask=c.susp.any(1)
        a[mask]=np.minimum(.5,a[mask])
    if style!='raw':a*=c.u.factor[:,None]
    if cash:a[~special,1]=0
    z=np.zeros_like(c.original)
    z[c.row,c.ids]=a*c.ok[:,None];z[:,c.cash]=1.-z[:,:c.cash].sum(1)
    if style=='full':z[np.isnan(np.asarray(weights)[c.mi])|special]=c.original[np.isnan(np.asarray(weights)[c.mi])|special]
    z[-1]=c.original[-1]
    assert np.max(abs(z.sum(1)-1))<1e-10 and z.min()>-1e-10
    return z
def common(m):
    c=load(m);arch=et.read(et.R/'serie_fasi.csv.gz');logs=et.read(et.R/'ordini_fasi.csv.gz')
    rows=[]
    def select(data,ref,code):
        return data[(data.market==m)&(data.scenario=='base')&(data.reference==ref)&(data.code==code)&(data.version=='D2')&(data.phase==0)]
    for x,ref,code in [(c.off,'UNICA','confronto'),(c.unit,'F8','combinata')]:
        a=select(arch,ref,code);v=select(logs,ref,code)
        err=abs(a.nav.values-x.nav).max()
        f=fills(x);pd.testing.assert_frame_equal(v[f.columns].reset_index(drop=True),f,atol=1.e-7,rtol=0.)
        assert err<1e-6 and np.array_equal(a.date.values,c.days.values)
        rows.append(dict(market=m,ref=ref,days=c.n,orders=len(f),nav_error=err,account_error=x.err))
    return rows
FEAT=['gap21','gap63','gap126','vol','rho','ratio','divers','resilience','drawgap','confirm']
def signal(price,v):
    p=np.log(price[-127:]);r=np.diff(p,axis=0);h=r[-63:];h=h[np.isfinite(h).all(1)]
    s=h.std(0,ddof=1);cov=np.cov(h.T);w=np.array([.9,.1])
    bottom=h[h[:,0]<=np.quantile(h[:,0],.2)]
    peak=pd.DataFrame(p).ffill().values[-1]-np.nanmax(p[-63:],axis=0)
    return [*(np.nansum(r[-n:,0])-np.nansum(r[-n:,1]) for n in (21,63,126)),s.mean(),np.corrcoef(h.T)[0,1],np.log(s[0]/s[1]),1-np.sqrt((w@cov@w)/cov[0,0]),np.mean(bottom[:,1]-bottom[:,0]),peak[0]-peak[1],float(v>.74)]
def inputs(m):
    c=load(m);ar=np.load(P/'et20/dati'/f'{m}.npz');dates=pd.DatetimeIndex(ar['dates']);nm=pd.Index(ar['names'])
    mat=ar['close'];op=ar['open'];ix=dates.get_indexer(c.days)
    assert (np.diff(ix)==1).all() and ix[0]>=126
    have=nm.get_indexer(c.names[:-2]);assert have.min()>=0
    assert np.array_equal(c.q['observed'][:,:-2],op[np.ix_(ix,have)]>0)
    plans=et.read(et.D/'piani.csv');plans=plans[plans.market==m].set_index('date')
    xs=[];evs=[]
    for k in c.ev:
        i=c.mi[k];t=ix[k];li=c.ids[k];nn=c.names[li];jj=nm.get_indexer(nn);p=mat[t-127:t,jj]
        assert dates[t-1]<c.days[k] and pd.Timestamp(plans.loc[c.days[k],'known'])<c.days[k]
        row=dict(market=m,month=MONTH[i],date=c.days[k],cutoff=dates[t-1],end=c.days[c.bound[i+1]],fav=nn[0],other=nn[1],base_w=1.-c.v[k],first=k==c.bound[i],
            change_role=bool(k>0 and li[0]==c.ids[k-1,1]),opens_missing=int((~c.q['observed'][k,li]).sum()),miss127=int((~np.isfinite(p)).sum()),misslast=int((~np.isfinite(p[-1])).sum()),joint63=int(np.isfinite(np.diff(p[-64:],axis=0)).all(1).sum()))
        evs.append(row)
        if k!=c.bound[i]:continue
        x=signal(p,c.v[k]);assert np.isfinite(x).all()
        np.testing.assert_array_equal(x,signal(mat[:t][:,jj],c.v[k]))
        xs.append(dict(**row,**dict(zip(FEAT,x))))
    return xs,evs
def episodes(job):
    m,i=job;c=load(m);st,en=c.bound[i:i+2];v=trim(c,en)
    rows=[]
    for rule,w,cash in [('E14',np.nan,False),('Solo',0.,False),('90_10',.1,False),('90cash',.1,True),('50_50',.5,False)]:
        pol=np.full(82,np.nan);pol[i]=w
        z=target(c,pol,cash=cash)
        assert np.allclose(z[:st],c.original[:st],rtol=0,atol=1e-12)
        x=simulate(v,z[:en+1],v.dist)
        err=np.max(abs(x.nav[:(en if rule=='E14' else st)+1]-c.unit.nav[:(en if rule=='E14' else st)+1]))
        assert err<1.e-6
        y=x.nav[st:]/x.nav[st]
        rows.append(dict(market=m,month=MONTH[i],date=c.days[st],end=c.days[en],rule=rule,logret=np.log(y[-1]),floor=np.log(y.min()),simple=y[-1]-1,
              orders=(x.i>=st).sum(),cost=x.fee[x.i>=st].sum()/x.nav[st],stops=x.l[st:en,8].sum(),blocked=x.l[st:en,11].sum(),stale=x.l[st:en,20].sum(),nav_error=x.err,prefix_error=err))
    return rows
if __name__=='__main__':
    save(sum([common(m) for m in M],[]),'parity')
    a=[inputs(m) for m in M]
    save(sum([x[0] for x in a],[]),'signals');save(sum([x[1] for x in a],[]),'plans')
    print(get('parity'),flush=True)
    with ProcessPoolExecutor(7) as pool:
        out=[]
        for i,v in enumerate(pool.map(episodes,[(m,i) for i in range(82) for m in M])):
            out+=v
            if (i+1)%30==0:print(i+1,flush=True)
    save(out,'episodes')
