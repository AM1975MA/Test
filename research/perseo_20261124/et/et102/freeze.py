"""ET102. Retain the ET96 signal without refitting and freeze both mechanical controls."""
from pathlib import Path
import numpy as np,pandas as pd,sys,gzip
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'et96'))
import predict96 as prior
c=prior.c;r=prior.r;markets=prior.M;ID=prior.ID;K=prior.K
O=H/'out';O.mkdir(exist_ok=True)
def put(a,k):pd.DataFrame(a).to_csv(O/(k+'.csv'),index=False,float_format='%.17g')
def get(k):return pd.read_csv(O/(k+'.csv'),float_precision='round_trip')
def pack(a,k):
    b=gzip.compress(a.to_csv(index=False,float_format='%.17g').encode(),mtime=0)
    if len(b)>390000:
        h=len(a)//2
        pack(a.iloc[:h],k+'_a');pack(a.iloc[h:],k+'_b')
    else:(O/(k+'.csv.gz')).write_bytes(b)
def unpack(k):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(k+'*.csv.gz'))],ignore_index=True)
def risk(m,a):
    raw=r.z.carica(m)
    day=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
    rows=[]
    for u in a.itertuples():
        k=day.get_loc(u.date);idx=names.get_indexer([u.buy,u.sell])
        assert min(idx)>=0 and k>=64 and str(day[k-1].date())==u.last_price<u.date
        window=raw['close'][k-64:k,idx].astype(float)
        ret=np.diff(np.log(np.where(window>0,window,np.nan)),axis=0)
        x=ret[:,0]-ret[:,1];x=x[np.isfinite(x)]
        sig=x.std(ddof=1)*np.sqrt(252) if len(x)>=42 else np.nan
        why=u.reason
        if why=='ok' and abs(u.share)<=1e-12:why='tie'
        if why=='ok' and not np.isfinite(sig):why='short'
        rows.append(dict(market=m,date=u.date,side=u.side,n_joint=len(x),spread_sigma=sig,
            sigma=u.amount*sig,status=why,allowed=(why=='ok')))
    return pd.DataFrame(rows)
def means(y,cut):
    train=y[(y.end<cut)&y.valid]
    assert train.date.is_unique and (train.date<train.end).all()
    return len(train),train.end.max(),train.net.mean() if len(train)>=12 else np.nan
def main():
    a=prior.get('inputs').sort_values(['market','date','share'],ascending=[True,True,False]).drop_duplicates(K)
    assert len(a)==246 and (a.share>=0).all() and (a.latest_plan<a.date).all()
    p=prior.get('predictions')
    y=prior.get('targets').query('scope=="native"')
    f=[]
    for m in markets:
        u=a[a.market==m]
        v=risk(m,u)
        b=p.merge(v,on=ID,how='inner',validate='1:1').sort_values('date')
        assert len(b)==58 and (b['last']<b.cut).all() and (b.cut<=b.date).all()
        hist=v[v.allowed].merge(y,on=ID,validate='1:1')
        sn=sd=0.
        for u in b.itertuples():
            n,last,mu=means(hist,u.cut)
            trimmed=hist[hist.end<u.cut].copy()
            assert means(trimmed,u.cut)==(n,last,mu) and last<u.cut
            k=np.sqrt(sn/sd) if sd else np.sqrt(.5)
            assert 0<=k<=1
            allow=bool(u.allowed);choose=allow and u.full==u.side
            if allow:
                assert np.isfinite([u.net_hat,u.sigma,u.margin]).all() and u.share>0
                assert not choose or u.margin>0
            f.append(dict(market=m,date=u.date,month=u.month,cut=u.cut,last_price=u.last_price,last_label=u.last,
                side=u.side,buy=u.buy,sell=u.sell,buy0=u.buy0,sell0=u.sell0,amount=u.amount,n_joint=u.n_joint,
                spread_sigma=u.spread_sigma,sigma=u.sigma,status=u.status,allowed=allow,model=u.net_hat,cost=u.cost,
                margin=u.margin,original=u.full,n_hist=n,last_mean=last,hist_mean=mu,
                S=int(choose)*u.side,M=int(allow)*u.side,R=int(allow)*u.side*k,scale=k,prior_S=sn,prior_M=sd))
            if allow:
                sd+=u.sigma**2
                if choose:sn+=u.sigma**2
    g=pd.DataFrame(f)
    assert len(g)==174 and not g.duplicated(K).any()
    put(g,'plans')
    print(g.groupby('market').agg(plans=('date','size'),eligible=('allowed','sum'),S=('S',lambda t:(t!=0).sum()),
            low_n=('n_hist','min'),through=('date','max')))
if __name__=='__main__':main()
