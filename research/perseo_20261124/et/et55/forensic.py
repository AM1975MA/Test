"""Funnel by date, common-set ranking, endpoint gaps and alternative daily availability."""
from u55 import *
V=['159','175','191','D159','D191']
def read(s):return pd.read_csv(O/(s+'.csv'),float_precision='round_trip')
def calc():
    out=[];measures=[];gaps=[];inc=[];scores={}
    for m in ['EU','TR','USA']:
        v=np.load(R/'corrette'/(m+'.npz'));d=pd.DatetimeIndex(v['dates']);z=v['close']
        for k in np.flatnonzero((d>='2024-11-28')&(d<='2024-12-04')):
            gaps.append(dict(market=m,origin=d[k],known=d[k-1],lag252=d[k-253],available=np.isfinite(z[k-253]).sum(),total=z.shape[1]))
    for n in V:
        q=pd.read_csv(W/n/'pairs.csv.gz').query("market=='EU'")
        p=read('proposals_'+n).query("market=='EU'").set_index('date')
        d=read('plans_'+n).query("market=='EU'").set_index('date')
        c=read('coverage_'+n).query("market=='EU' and date>='2022-01-01' and date<'2026-11-01'").set_index('date')
        a=read('scores_'+n)
        scores[n]=a[~a.ticker.isin(ADD)].set_index(['date','ticker'])
        prev=set()
        price=np.load(W/n.lstrip('D')/'m2_work/corrette/EU.npz')
        op=pd.DataFrame(price['open'],index=pd.DatetimeIndex(price['dates']),columns=price['names'])
        for dt,b in d.iterrows():
            base={b.anchor_a,b.anchor_b}
            if dt in c.index:
                z=c.loc[dt]
                f=q[(q.date==dt)&q.UNION&~q.anchor].copy()
                f=f[[len({u,v}&base)==1 for u,v in zip(f.a,f.b)]] if len(f) else f
                f['new']=[next(iter({u,v}-base)) for u,v in zip(f.a,f.b)]
                f['net_pred']=f.pr-np.array([.0017*(len({u,v}-prev)-len(base-prev)) for u,v in zip(f.a,f.b)])
                known=z.active and len(f)>0 and f.pr.notna().all()
                j=f[f.net_pred>1e-12] if known else f.iloc[:0];h=j[j.pd<=1e-12]
                assert (len(h)>0)==(dt in p.index)
                prop=p.loc[dt] if dt in p.index else None
                sym=next(iter({prop.a,prop.b}-base)) if prop is not None else ''
                other=next(iter(base-{prop.a,prop.b})) if prop is not None else ''
                winner=j.sort_values(['net_pred','a','b'],ascending=[False,True,True]).head(1)
                spread=np.nan
                if sym:
                    v=op.loc[[dt,prop.end],[sym,other]].values
                    if (v>0).all():spread=v[1,0]/v[0,0]-v[1,1]/v[0,1]
                row=dict(universe=n,date=dt,status=z.reason,active=z.active,n=z.n,priced=bool(known),shortlist=f.new.nunique(),add_shortlist=f.loc[f.new.isin(ADD),'new'].nunique(),before=len(j),after=len(h),add_before=j.new.isin(ADD).sum(),add_after=h.new.isin(ADD).sum(),unrestricted=winner.new.iloc[0] if len(winner) else '',challenger=sym,removed=other,passive_spread=spread,new=sym in ADD,calibrated=b.calibrated,mean=b.score,prob=b.prob,accepted=b.accepted,changed=b.changed)
                out.append(row)
            prev=base
        assert len(c)==58
        for m in ['EU','USA','TR']:
            a=read('plans_'+n).query("market==@m and date>='2022-01-01' and date<'2026-11-01'")
            x=read('proposals_'+n).query("market==@m and date>='2022-01-01' and date<'2026-11-01'")
            h=x[x.calibrated]
            ok=read('coverage_'+n).query("market==@m and date>='2022-01-01' and date<'2026-11-01'")
            measures.append(dict(universe=n,market=m,plans=len(a),active=ok.active.sum(),proposals=a.proposal.sum(),calibrated=len(h),max_prob=h.prob.max(),mean_ok=(h['mean']>0).sum(),prob_ok=(h.prob>.5).sum(),accepted=a.accepted.sum(),changes=a.changed.sum(),raw=h.pred.mean(),corrected=h['mean'].mean(),realized=h.net.mean(),wins=(h.net>0).sum()))
    common=scores['159'].dropna(subset=['native_logret','ridge_raw']).index
    for v in scores.values():common=common.intersection(v.dropna(subset=['ridge_raw','native_logret']).index)
    for n,x in scores.items():
        for dt,g in x.loc[common].groupby(level='date'):
            if len(g)<10:continue
            u=g.native_logret
            for k in ['ridge_raw','top_raw','D_LIST']:
                s=g[k];top=s.nlargest(2).index
                inc.append(dict(universe=n,date=dt,model=k,n=len(g),ic=s.rank().corr(u.rank()),spread=u.loc[top].mean()-u.mean()))
    save(inc,'common_rank');save(measures,'funnel');save(out,'gate');save(gaps,'gaps')
    a=read('selection')
    e=[]
    for g,h in a.groupby('group'):
        v=h[h.changed];t=v.other.value_counts(normalize=True)
        e.append(dict(group=g,substitutions=len(v),distinct=len(t),wins=(v.ret_second>v.ret_orig).sum(),missing=v.ret_second.isna().sum(),HHI=(t**2).sum(),effective=1/(t**2).sum() if len(t) else np.nan,VVSM=(v.other=='VVSM.DE').sum(),USPY=(v.other=='USPY.DE').sum()))
    save(e,'concentration')
if __name__=='__main__':calc()
