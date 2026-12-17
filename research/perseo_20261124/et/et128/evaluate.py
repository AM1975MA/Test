from run128 import *
def read(m,prefix):
    return pd.concat([rd(k) for k in sorted(out.glob(prefix+'_'+m+'*.csv.gz'))],ignore_index=True)
def score():
    contrasts=[];pool=[];cases=[];aexit=[];cross=[];bns=[];summary=[]
    for m in M:
        a=rd(out/f'accounts_{m}.csv').set_index('key')
        mo=read(m,'months');t=mo.pivot(index='month',columns='key',values='log')*1.e4
        fees=mo.pivot(index='month',columns='key',values='fee').mean()*1e4
        local=read(m,'local');z=read(m,'distances')
        assert len(t)==58 and t.notna().all().all() and len(a)==49
        for key,row in a.iterrows():
            plan,d,r,sc=key.split('-')
            ref='-'.join([plan,'fixed',r,sc]);diff=t[key]-t[ref]
            w=a.loc[ref]
            assert abs(diff.sum()/1e4-np.log(row.final/w.final))<1e-8
            cases.append(dict(market=m,key=key,**row.to_dict(),fee_bp=fees[key],dcagr=row.cagr-w.cagr,ddd=row.dd-w.dd,
                     dvol=row.vol-w.vol,dworst=row.worst3-w.worst3,dlog_bp=diff.mean(),wins=(diff>1.e-6).sum(),
                     minus3_log_pct=diff.nsmallest(55).sum()/100,d24=row.cagr24-w.cagr24))
        def gap(p,d,ref='fixed',r='shock'):
            return t['-'.join([p,d,r,'base'])]-t['-'.join([p,ref,r,'base'])]
        for d in ['vol','tail']:
            for p in MAIN:
                for comp,v in [('fixed',gap(p,d)),('wide',gap(p,d,'wide')),('reentry',gap(p,d,r='lock')-gap(p,d))]:
                    contrasts.append([m,p,d,comp]);pool.append(v.to_numpy())
            contrasts.append([m,'PO_equal-UNICA',d,'plan']);pool.append((gap('PO_equal',d)-gap('UNICA',d)).to_numpy())
        for p in ALL:
            h=local[local.plan==p];obs=z[z.plan==p]
            ref=h[(h.stop=='fixed')&h.valid].set_index(['date','ticker'])
            assert ref.index.is_unique and ref.sold.all()
            for d in DIST:
                g=h[h.stop==d];s=g[g.valid].set_index(['date','ticker'])
                assert ref.index.equals(s.index)
                x=s.net_bp;delta=x-ref.net_bp;inactive=~s.sold
                change=delta.abs()>1.e-8
                aexit.append(dict(market=m,plan=p,stop=d,events=len(g),valid=len(s),omitted=len(g)-len(s),
                    sold=s.sold.sum(),avoided=inactive.sum(),skipped_good=(inactive&(ref.net_bp<0)).sum(),
                    skipped_bad=(inactive&(ref.net_bp>0)).sum(),changed=change.sum(),worse=(delta< -1e-8).sum(),
                    gain_bp=x.clip(lower=0).sum()/len(x),giveup_bp=-x.clip(upper=0).sum()/len(x),
                    net_bp=x.mean(),delta_bp=delta.mean(),from_skips_bp=delta[inactive].sum()/len(x),
                    from_later_bp=delta[~inactive].sum()/len(x),worst_bp=delta.min(),p05_bp=delta.quantile(.05),
                    improvement_bp=delta.clip(lower=0).mean(),sacrifice_bp=-delta.clip(upper=0).mean(),
                    mean_pct=obs[d].mean()*100 if d in ['vol','tail'] else {'off':np.nan,'fixed':5.5,'wide':8}[d],
                    above_floor_pct=100*(obs[d]>.055).mean() if d in ['vol','tail'] else np.nan,
                    fallback=obs['fallback_'+d].sum() if d in ['vol','tail'] else 0,observations=len(obs)))
                if d in ['vol','tail']:
                    for (dt,sym),v in delta[change].items():
                        cross.append([m,p,d,dt,sym,s.loc[(dt,sym),'distance'],not inactive.loc[(dt,sym)],v])
    vals=np.array(pool).T;assert vals.shape==(58,42)
    n=len(vals);mu=vals.mean(axis=0)
    for size in (6,3,12):
        rng=np.random.default_rng(20261212)
        i=(rng.integers(n,size=(12000,-(-n//size),1))+np.arange(size))%n
        err=vals[i.reshape(12000,-1)[:,:n]].mean(axis=1)-mu
        sd=err.std(axis=0,ddof=1);q=np.quantile((abs(err)/np.where(sd>1.e-12,sd,np.inf)).max(axis=1),.95)
        for label,v,se in zip(contrasts,mu,sd):
            h=q*se if se>1.e-12 else np.nan
            bns.append([*label,size,v,v-h,v+h])
    acc=pd.DataFrame(cases)
    for (m,p,d),g in acc[(acc.reentry=='shock')&acc.plan.isin(MAIN)&acc.stop.isin(['vol','tail'])].groupby(['market','plan','stop']):
        assert len(g)==4;f=g[g.scenario=='base'].iloc[0];stress=g[g.scenario!='base']
        keep=f.dcagr>=.5 and stress.dcagr.min()>=0 and g.ddd.min()>=-1 and f.minus3_log_pct>0
        summary.append([m,p,d,f.dcagr,f.ddd,stress.dcagr.min(),g.ddd.min(),f.minus3_log_pct,keep])
    write(acc,'all');write(pd.DataFrame(aexit),'events')
    write(pd.DataFrame(cross,columns='market plan stop date ticker threshold sold delta_bp'.split()),'changes')
    write(pd.DataFrame(bns,columns='market plan stop comparison block mean_bp lo hi'.split()),'bands')
    write(pd.DataFrame(summary,columns='market plan stop dcagr ddd min_stress min_dd minus3_log_pct pass_screen'.split()),'screen')
if __name__=='__main__':score()
