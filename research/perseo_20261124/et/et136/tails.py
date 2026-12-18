"""ET136B. Conditional uniform-order benchmark using locked orders only."""
from predict import *
B=Path('et136/b')
null=dict(rho=0.,high=.2,low=.2,tails=.4,net=0.)
def diagnose():
    orders=rd(L/'orders.csv.gz').set_index('row')
    ranks=rd(O/'realized.csv').set_index('row')
    ref=rd(O/'monthly.csv').set_index(['market','month','model'])
    cov=rd(O/'coverage.csv').set_index(['market','month'])
    keys=many('forecast')[KEY].loc[ranks.index]
    records=[];positions=[]
    for (m,t),g in keys[keys.date.ge('2024')].groupby(KEY):
        assert len(g)==10 and cov.loc[(m,t[:7]),'status']=='ok'
        z=ranks.loc[g.index,'realized_rank'].to_numpy()
        hi=credit(-z,2);lo=credit(z,2)
        assert np.isclose(hi.sum(),2) and np.isclose(lo.sum(),2)
        for k in METHODS:
            r=orders.loc[g.index,k].to_numpy()
            sel=r<=2
            high=hi[sel].mean();low=lo[sel].mean()
            rho=np.corrcoef(r,z)[0,1]
            prev=ref.loc[(m,t[:7],k)]
            assert abs(high-prev.hit2)<1e-12 and abs(rho-prev.rho)<1e-12
            records.append(dict(market=m,month=t[:7],model=k,rho=rho,high=high,low=low,mid=1-high-low,tails=high+low,net=high-low))
            for ix,y,h,b in zip(r,z,hi,lo):
                positions.append(dict(market=m,model=k,place=ix,future=y,high=h,low=b))
    f=pd.DataFrame(records)
    write(f,B/'monthly.csv')
    s=f.groupby(['market','model'],as_index=False).agg(months=('month','size'),**{k:(k,'mean') for k in [*null,'mid']})
    write(s,B/'summary.csv')
    write(pd.DataFrame(positions).groupby(['market','model','place'],as_index=False).mean(),B/'positions.csv')
    print(s.round(4).to_string(index=False))
    cal=pd.period_range('2024-01','2026-10',freq='M').astype(str)
    vals=[];desc=[]
    for (m,k),g in f.groupby(['market','model']):
        for name,center in null.items():
            a=g.set_index('month')[name]-center
            vals.append(a.reindex(cal).to_numpy())
            desc.append(dict(market=m,model=k,metric=name,months=len(a),delta=a.mean()))
    x=np.stack(vals,axis=1);assert x.shape==(34,120)
    valid=np.isfinite(x).astype(float);mu=np.nanmean(x,axis=0);x=np.nan_to_num(x)
    rng=np.random.default_rng(1362);n=12000;out=[]
    for l in [6,3,12]:
        bs=[]
        while sum(len(y) for y in bs)<n:
            starts=rng.integers(0,34,size=(n,(34+l-1)//l))
            j=((starts[:,:,None]+np.arange(l))%34).reshape(n,-1)[:,:34]
            times=np.zeros((n,34))
            np.add.at(times,(np.arange(n)[:,None],j),1)
            den=times@valid;ok=(den>0).all(1)
            bs.append((times[ok]@x)/den[ok])
        b=np.concatenate(bs)[:n];se=b.std(0,ddof=1);active=se>=1e-12
        q=np.quantile((abs(b[:,active]-mu[active])/se[active]).max(axis=1),.95)
        for i,r in enumerate(desc):
            out.append(dict(**r,block=l,se=se[i],critical=q,constant=not active[i],lo=mu[i]-q*se[i] if active[i] else np.nan,hi=mu[i]+q*se[i] if active[i] else np.nan))
    write(out,B/'bands.csv')
    h=pd.DataFrame(out);print(h[(h.lo>0)|(h.hi<0)].round(5).to_string(index=False))
if __name__=='__main__':diagnose()
