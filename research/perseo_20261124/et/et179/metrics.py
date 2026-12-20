"""Confronti appaiati per la replica di ET174, con contributi additivi in Brier."""
from shared import *
def bands(df,kind):
    df=df.dropna()
    n=len(df);x=df.to_numpy();means=x.mean(0)
    rng=np.random.default_rng(20261212);rows=[]
    for b in (6,3,12):
        ix=((rng.integers(0,n,(12000,(n+b-1)//b,1))+np.arange(b))%n).reshape(12000,-1)[:,:n]
        draws=x[ix].mean(1);sd=draws.std(0,ddof=1);z=sd>1.e-13
        critical=np.quantile((abs(draws[:,z]-means[z])/sd[z]).max(1),.95) if z.any() else np.nan
        for k,key in enumerate(df):
            estimate=means[k];half=critical*sd[k] if n>=24 and z[k] else np.nan
            rows.append(dict(family=kind,m=key[0],ref=key[1],block=b,months=n,estimate=estimate,sd=sd[k],crit=critical,lo=estimate-half,hi=estimate+half))
    return pd.DataFrame(rows)

def predictive(z):
    matrices=[];summary=[];gates=[]
    for group in ['all','F7','other','fav','mate','changed']:
        comp={}
        for m in M:
            t=z[(z.m==m)&(z.group==group)].set_index('month').sort_index()
            if t.empty:continue
            for ref,k in [('ET90','A0'),('ET130','A1')]:
                gain=t[k]-t.A2
                comp[(m,ref)]=gain
                summary.append(dict(group=group,m=m,ref=ref,n=t.n.sum(),months=len(t),old=t[k].mean(),new=t.A2.mean(),
                    gain=gain.mean(),rel=gain.mean()/t[k].mean(),positive=(gain>0).sum(),
                    without3=gain.sort_values().iloc[:-3].mean() if len(t)>3 else np.nan))
        if group not in ('all','F7'):continue
        fam='A' if group=='all' else 'F7'
        iv=bands(pd.DataFrame(comp),fam);matrices.append(iv)
        for ref in ['ET90','ET130']:
            u=iv[(iv.ref==ref)&(iv.block==6)]
            passed=bool((u.estimate>0).all() and (u.lo>0).any() and not (u.hi<0).any())
            gates.append(dict(group=group,ref=ref,positive=(u.estimate>0).sum(),lower=(u.lo>0).sum(),negative=(u.hi<0).sum(),passed=passed))
    return pd.concat(matrices,ignore_index=True),pd.DataFrame(summary),pd.DataFrame(gates)
def measure():
    check('et179/frozen.sha256')
    a=rd('et174/forecasts.csv.gz');r=rd('et174/realized.csv.gz');p=read('decisions').set_index(['m','date'])
    cov=rd('et174/coverage.csv').set_index(['m','date'])
    z=a.merge(r,on=KEY+['f7'],how='left',validate='1:1',indicator=True)
    assert len(z)==55088 and len(r)==53437 and z.y.notna().sum()==52270
    obs=rd('et174/scores.csv').query("task=='A'").set_index(['m','date','group'])
    rows=[];attrib=[];order=[];ex=[]
    for (m,dt),g in z.groupby(['market','date'],sort=False):
        plan=p.loc[m,dt];c=cov.loc[m,dt];d=dict(m=m,date=dt,month=dt[:7])
        w=g.sort_values('A0',kind='stable')
        f=np.diff(w.A0);l=np.diff(w.A2);assert (l>=-1.e-14).all()
        def ties(q):
            n=q.value_counts()
            return int((n*(n-1)//2).sum())
        order.append(dict(**d,n=len(g),ties_0=ties(w.A0),ties_2=ties(w.A2),
            added_ties=ties(w.A2)-ties(w.A0),descending_2=(l<0).sum(),descending_1=(np.diff(w.A1)<0).sum()))
        h=g[g.y.notna()].copy()
        assert g._merge.eq('both').eq(c.complete).all()
        assert c.forecasts==len(g) and c.valid==len(h) and c.holders_valid==h.f7.sum()
        if not c.complete:
            assert h.empty
            continue
        target=(h.y.abs()>=.05).to_numpy(float)
        assert np.isfinite(target).all() and h.f7.sum()==2
        loss=(h[['A0','A1','A2']].to_numpy()-target[:,None])**2
        holder=h.f7.to_numpy()
        gain=loss[:,1]-loss[:,2]
        attrib.append(dict(**d,n=len(h),n_pair=holder.sum(),gain=gain.mean(),
               pair=gain[holder].sum()/len(h),other=gain[~holder].sum()/len(h)))
        masks={'all':np.ones(len(h),bool),'F7':holder,'other':~holder,'fav':(h.ticker==plan.fav).to_numpy(),
              'mate':(h.ticker==plan.mate).to_numpy()}
        if plan.H21!=plan.H11:masks['changed']=holder
        for tag,mask in masks.items():
            n=mask.sum();assert n>0
            raw,old,new=loss[mask].mean(axis=0)
            rows.append(dict(**d,group=tag,n=n,events=int(target[mask].sum()),A0=raw,A1=old,A2=new))
            if tag in ['all','F7']:
                ref=obs.loc[m,dt,tag]
                assert ref.n==n
                ex.append(np.max(np.abs([ref.raw-raw,ref.old-old,ref.new-new])))
    assert max(ex)<1.e-13 and len(ex)==200
    scores=pd.DataFrame(rows);mt,tab,gates=predictive(scores)
    ref=rd('et174/bands.csv').query("family=='A'").reset_index(drop=True)
    pd.testing.assert_frame_equal(mt[mt.family=='A'].reset_index(drop=True),ref,atol=2.e-12,rtol=0.)
    out=pd.DataFrame(attrib)
    assert np.max(abs(out.pair+out.other-out.gain))<1.e-14
    for name,value in [('scores',scores),('predictive',tab),('bands_prediction',mt),('gates_prediction',gates),
         ('attribution',out),('ordering',order)]:save(value,name+'.csv')
    print('Errore massimo Brier',max(ex))
    print(tab.query("ref=='ET130'").round(7).to_string(index=False))
    print(gates.to_string(index=False))
    print(out.groupby('m')[['gain','pair','other']].mean())
    print(pd.DataFrame(order).groupby('m')[['added_ties','descending_1','descending_2']].sum())
if __name__=='__main__':measure()
