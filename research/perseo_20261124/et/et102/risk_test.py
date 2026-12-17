"""Simultaneous blocks, paired on the calendar. No normalized path is a trading signal."""
from freeze import *
def matched(u,s,m,kind):
    # (...,months) simple returns. The scaling factors are always in [0,1].
    ref=u if kind=='active' else np.zeros_like(u)
    da=s-ref;db=m-ref
    x=da.std(axis=-1,ddof=1,keepdims=True);y=db.std(axis=-1,ddof=1,keepdims=True)
    lo=np.minimum(x,y)
    a=np.divide(lo,x,out=np.zeros_like(x),where=x>0)
    b=np.divide(lo,y,out=np.zeros_like(y),where=y>0)
    left=ref+a*da;right=ref+b*db
    assert min(left.min(),right.min())>-1
    assert a.max()<=1 and b.max()<=1
    np.testing.assert_allclose((left-ref).std(axis=-1),(right-ref).std(axis=-1),atol=1.e-13,rtol=0)
    return left,right,a.squeeze(-1),b.squeeze(-1)
def active(u,s,m):
    left,right,_,_=matched(u,s,m,'active')
    return 12*(np.log1p(left)-np.log1p(right)).mean(-1)
def sample(n,block):
    rng=np.random.default_rng(20261212)
    return ((rng.integers(n,size=(12000,(n+block-1)//block,1))+np.arange(block))%n).reshape(12000,-1)[:,:n]
def intervals(fam,metrics,n,mu,vals,b):
    sd=vals.std(0,ddof=1);ok=sd>1.e-14
    critical=np.quantile(np.abs((vals[:,ok]-mu[ok])/sd[ok]).max(1),.95) if ok.any() else np.nan
    rows=[]
    for j,(k,m) in enumerate(metrics):
        err=critical*sd[j] if ok[j] and n>=24 else np.nan
        rows.append(dict(family=fam,metric=k,market=m,n=n,block=b,point=mu[j],lo=mu[j]-err,hi=mu[j]+err,reps=len(vals)))
    return rows
def main():
    a=get('accounts').query('why.isna() and scenario=="base"').set_index(['market','rule'])
    f=get('plans');p=get('predictive')
    b=get('months').pivot(index=['market','month'],columns='key',values='log').reset_index()
    arms=['UNICA','F7','M','R']
    for k in arms:b['vs_'+k]=12*(b.S_base-b[k+'_base'])
    d=b.merge(p,on=['market','month'],how='outer',validate='1:1')
    assert len(d)==174
    rows=[];sens=[];risk=[];atpar=[];data={};path=[]
    for m in markets:
        fp=f[f.market==m]
        t=b[b.market==m].sort_values('month')
        def ret(k):return np.expm1(t[k+'_base'].values)
        u=ret('UNICA');s=ret('S');me=ret('M')
        data[m]=(u,s,me)
        for k in ['S','M','R','UNICA','F7']:
            v=ret(k)
            act=fp[k].abs()*fp.sigma.fillna(0) if k in ['S','M','R'] else np.zeros(len(fp))
            risk.append(dict(market=m,rule=k,ex_ante_rms=np.sqrt(np.mean(act**2)) if k!='F7' else np.nan,
                     ex_post_te=np.std(v-u,ddof=1)*np.sqrt(12),total_vol=v.std(ddof=1)*np.sqrt(12),
                     downside=np.sqrt((v.clip(max=0)**2).mean()*12)))
            for ctl in ['UNICA','F7','M','R']:
                if k not in ['S','M'] or k==ctl:continue
                gap=12*(np.log1p(v)-np.log1p(ret(ctl)))
                for label,l in [('all',gap),('since24',gap[24:])]:
                    sens.append(dict(market=m,metric=k+'-'+ctl,sample=label,n=len(l),point=l.mean(),
                                no_one=np.sort(l)[:-1].mean(),no_three=np.sort(l)[:-3].mean()))
        for mode in ['active','total']:
            left,right,x,y=matched(u,s,me,mode)
            years=a.loc[(m,'S'),'years']
            ls=np.log1p(left);lm=np.log1p(right)
            ca=np.expm1(ls.sum()/years);cb=np.expm1(lm.sum()/years)
            atpar.append(dict(market=m,mode=mode,scale_S=x,scale_M=y,risk=(left-u if mode=='active' else left).std(ddof=1)*np.sqrt(12),
                    cagr_S=ca,cagr_M=cb,delta=100*(ca-cb),log=12*(ls-lm).mean()))
            for dt,l,h in zip(t.month,left,right):
                path.append(dict(market=m,month=dt,mode=mode,S=l,M=h))
    for fam,metrics in [('forecast',['vs_zero','vs_mean']),('account',['vs_'+k for k in arms])]:
        grid=d.pivot(index='month',columns='market',values=metrics)
        assert grid.index.tolist()==pd.period_range('2022-01','2026-10',freq='M').astype(str).tolist()
        n=len(grid);same=grid.notna().all(axis=1).to_numpy()
        mu=grid[same].mean().values
        raw=grid.fillna(0.).to_numpy()*same[:,None]
        for block in [6,3,12]:
            idx=sample(n,block);den=same[idx].sum(1)
            vals=raw[idx].sum(1)[den>0]/den[den>0,None]
            rows+=intervals(fam,grid.columns,same.sum(),mu,vals,block)
    mu=np.array([active(*data[m]) for m in markets])
    for block in [6,3,12]:
        idx=sample(58,block)
        vals=np.column_stack([active(*(z[idx] for z in data[m])) for m in markets])
        rows+=intervals('matched',[('active',m) for m in markets],58,mu,vals,block)
    for k,z in [('risk',risk),('parity',atpar),('synthetic',path),('bands',rows),('sensitivity',sens)]:put(z,k)
    print(get('parity').round(5).to_string(index=False))
    print(get('bands').query('block==6').round(5).to_string(index=False))
if __name__=='__main__':main()
