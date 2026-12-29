"""Post-run diagnostics only. No fitting and no modification of scores."""
from evaluate_f import *
def changes():
    x=pd.read_csv(P/'F1_invalidated.csv')
    y=pd.read_csv(R/'signal.csv')
    keys=['market','view','H','model','target']
    q=x.merge(y,on=keys,suffixes=['_F1','_F2'],validate='1:1')
    q['change']=q.rank_ic_F2-q.rank_ic_F1
    assert (q[q.market.ne('USA')].change.abs()<1e-10).all()
    q[keys+['rank_ic_F1','rank_ic_F2','change','nominal_F1','nominal_F2']].to_csv(P/'revision_impact.csv',index=False)
    m=pd.read_parquet(P/'USA_outcomes.parquet')
    f=pd.read_parquet(P/'F1_labels.parquet')
    d=f.merge(m,on=['view','asset','sid','H'],how='outer',indicator=True,suffixes=['_F1','_F2'],validate='1:1')
    same=np.isclose(d.fwd_F1,d.fwd_F2,equal_nan=True)
    alert=d[(~same)|d._merge.ne('both')].copy()
    alert.to_csv(P/'changed_labels.csv',index=False)
    return dict(changed_labels=len(alert),max_abs_shift=float(q.change.abs().max()),flips=int((q.nominal_F1!=q.nominal_F2).sum()))
def compare():
    base=pd.read_csv(R/'signal.csv')
    out=[]
    for m in ['TR','USA','EU']:
        for h in [5,21]:
            pairs=[]
            for v in views:
                a=pd.read_parquet(P/f'{m}_{v}_{h}_scores.parquet')
                pairs.append(a[a.used&a.fwd.notna()])
            both=pairs[0].merge(pairs[1],on=['sid','asset'],suffixes=['_r','_s'],validate='1:1')
            assert np.allclose(both.fwd_r,both.fwd_s)
            for t,g in both.groupby('sid'):
                if len(g)<10:continue
                for view,suffix in [('RESEARCH','_r'),('STRESS','_s')]:
                    obs=g[[k+suffix for k in names]].to_numpy()
                    out.append([m,view,h,t,len(g),*icmat(obs,g.fwd_r.values)])
    common=pd.DataFrame(out,columns=['market','view','H','sid','n']+names)
    common.to_parquet(P/'common_ic.parquet',index=False)
    ic=pd.read_parquet(P/'ic.parquet')
    rows=[]
    for key,q in ic.groupby(['market','view','H']):
        m,v,h=key
        g=common[(common.market==m)&(common.view==v)&(common.H==h)]
        for col in names:
            year=pd.to_datetime(q.date).dt.year
            # Keep all years but require at least half the annual schedule for year-by-year checks.
            yrs=sorted(y for y,n in year.value_counts().items() if n>=int(126/h))
            loo=np.array([q.loc[year.ne(y),col].mean() for y in yrs])
            rows.append([m,v,h,col,len(g),g.n.median(),g[col].mean(),(g[col]-g.mom63).mean(),
                q.loc[year.lt(2026),col].mean(),q.loc[year.eq(2026),col].mean(),loo.min(),loo.max(),
                len(yrs),sum(q.loc[year.eq(y),col].mean()>0 for y in yrs)])
    b=pd.DataFrame(rows,columns=['market','view','H','score','common_dates','common_size','common_IC','common_delta',
        'pre2026','year2026','omit_year_min','omit_year_max','years','years_positive'])
    b.to_csv(R/'sensitivity.csv',index=False)
    base['score']=np.where(base.model.eq('mom63'),'mom63',base.model+'_'+base.target)
    both=base.merge(b,on=['market','view','H','score'],validate='1:1')
    a=both[both.model.ne('mom63')]
    z=a.pivot(index=['market','H','score'],columns='view',values='nominal')
    full=both.pivot(index=['market','H','score'],columns='view',values=['rank_ic','delta','t','t_delta','p_holm','p_delta_holm','nominal','full_ic','common_IC','n','hit','icir'])
    full.columns=['_'.join(q) for q in full.columns]
    full.to_csv(R/'paired.csv')
    sizes=[]
    for m in ['TR','USA','EU']:
        g=pd.read_csv(P/(m+'_dates.csv'))
        for key,d in g.groupby(['H','phase']):
            low=d.nsmallest(1,'jaccard').iloc[0]
            sizes.append([m,*key,len(d),d.jaccard.mean(),d.jaccard.median(),d.jaccard.min(),low.date,
                    int((d.jaccard<.5).sum()),int(d.stress.min()),d.research.median(),d.stress.median()])
    pd.DataFrame(sizes,columns=['market','H','phase','dates','mean','median','min','first_worst','below_half','min_stress','research_med','stress_med']).to_csv(R/'breadth.csv',index=False)
    return dict(count=len(a),nominal=int(a.nominal.sum()),stable=int(z.all(axis=1).sum()),robust=int(a.robust.sum()),
         min_holm=float(a.p_holm.min()),min_delta_holm=float(a.p_delta_holm.min()))
if __name__=='__main__':
    green()
    out={'revision':changes(),'comparison':compare()}
    print(out)
    (R/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
