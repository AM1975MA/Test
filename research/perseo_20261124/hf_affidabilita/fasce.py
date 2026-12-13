"""HF03B. A multi-horizon yardstick, recalibrated separately for each eligible population."""
from valutazione import *

MODE=['multi','toto','mix']
def new_forecasts(z):
    scale=z[['vol5','vol10','vol21','vol42','vol63','contextvol','ewm']].to_numpy()
    a=z.copy()
    a['multi']=np.sqrt(np.mean(scale**2,axis=1))
    a['toto']=a.width
    a['mix']=np.sqrt(a['multi']*a.toto)
    assert a[MODE].gt(1e-8).all().all()
    results=[]
    for group,mask in [('ten',a.in10),('pair',a.incumbent)]:
        universe=a.loc[mask]
        for q,pred in universe[universe.date.ge(START)].groupby(universe.date.dt.to_period('Q')):
            training=universe[universe.valid&universe.end.lt(q.start_time)]
            assert counts(training).min()>=12
            for m,g in pred.groupby('market'):
                t=training[training.market==m]
                e=abs(t.y-t.T2)
                k=np.quantile(e.to_numpy()[:,None]/t[MODE].to_numpy(),.8,axis=0)
                spread=g[MODE].to_numpy()*k
                frame=g[K+['row','T2']].assign(group=group,latest=t.end.max())
                frame[MODE]=spread
                results.append(frame)
    return pd.concat(results,ignore_index=True)

def evaluate_intervals(z,forecast):
    records=[]
    for tag,(col,flag,_) in HORIZONS.items():
        linked=forecast.merge(z.loc[z[flag],['row',col]],on='row',validate='m:1')
        e=linked[col]-linked.T2
        for arm in MODE:
            h=linked[arm]
            gap=(abs(e)-h).clip(lower=0)
            f=linked[K+['group']].assign(score=2*h+10*gap,coverage=(gap==0).astype(float),span=2*h,
                                    below=(e< -h).astype(float),above=(e>h).astype(float))
            records.append(f.groupby(K+['group'],as_index=False).mean(numeric_only=True).assign(support=tag,arm=arm))
    d=pd.concat(records,ignore_index=True)
    d['month']=d.date.dt.strftime('%Y-%m')
    return d

def summary(d):
    stats_list=[]; inter=[]
    for sup in ('base','d2','month','since23'):
        data=variables(d,sup)
        grid=calendar('2023-01' if sup=='since23' else '2022-07')
        h=data.pivot(index=['market','month','group'],columns='arm',values='score')
        change=h[['toto','mix']].rsub(h.multi,axis=0)
        mat=change.unstack(['market','group']).reindex(grid)
        assert mat.shape[1]==12
        common=mat.dropna().index
        for b in (6,3,12):
            inter.append(common_bands(mat,b).reset_index().assign(support=sup))
        for sample,g in [('own',data),('common',data[data.month.isin(common)])]:
            for (m,group,arm),r in g.groupby(['market','group','arm']):
                part=h.loc[(m,r.month.tolist(),group),:].copy()
                part=part.assign(gain=part.multi-part[arm]).sort_values('gain',ascending=False)
                def pct(i):
                    return 100*part.gain.iloc[i:].sum()/part.multi.iloc[i:].sum()
                stats_list.append(dict(market=m,group=group,arm=arm,sample=sample,support=sup,n=len(part),
                     score=r.score.mean(),span=r.span.mean(),coverage=r.coverage.mean(),
                     below=r.below.mean(),above=r.above.mean(),pct=pct(0),omit1=pct(1),omit3=pct(3),
                     wins=int((part.gain>0).sum()),gain=part.gain.mean()))
    s=pd.DataFrame(stats_list)
    b=pd.concat(inter,ignore_index=True)
    save(s,'B_fasce',False)
    save(b,'B_bande',False)
    v=s.query('sample=="common" and support=="base"').merge(b.query('support=="base" and block==6'),on=['market','group','arm','support','n'])
    assert len(v)==12 and (v.n==45).all()
    np.testing.assert_allclose(v.gain,v.estimate,atol=1.e-12)
    print(v[['market','group','arm','pct','omit1','omit3','coverage','span','lo','hi']].round(5).to_string(index=False))
    save(v,'B_principale',False)

def changes(fc):
    rows=[]; total=[]
    for sup in HORIZONS:
        y,_=outcomes(fc['forecast'],sup)
        d=fc['date'].merge(y,on=K,validate='1:1')
        d=d[d.date.ge(START)].copy()
        d['month']=d.date.dt.strftime('%Y-%m')
        n=d.groupby('month').market.nunique()
        d['shared']=d.month.isin(n[n==3].index)
        for target in ['mae','orig_fail','t2_fail','weight_fail']:
            thr=d.mae_threshold if target=='mae' else .5
            new=d['pred_'+target+'_toto']>thr
            old=d['pred_'+target+'_price']>thr
            actual=d[target]>thr
            a=d[K+['shared','portfolio','tilt_edge']].assign(support=sup,target=target,actual=actual,
                   old=old,new=new,fixed=(actual==new)&(old!=new),broken=(actual==old)&(old!=new))
            rows.append(a[a.old!=a.new])
            for sample,s in [('own',a),('common',a[a.shared])]:
                for m,w in s.groupby('market'):
                    total.append(dict(market=m,support=sup,sample=sample,target=target,n=len(w),events=w.actual.sum(),
                                 alerts_old=w.old.sum(),alerts_new=w.new.sum(),hits_old=(w.old&w.actual).sum(),
                                 hits_new=(w.new&w.actual).sum(),corrected=w.fixed.sum(),worsened=w.broken.sum()))
    save(pd.concat(rows,ignore_index=True),'B_allarmi_date',False)
    save(pd.DataFrame(total),'B_allarmi',False)

if __name__=='__main__':
    fc=pd.read_pickle('tmp/forecasts.pkl')
    z=fc['forecast']
    v=new_forecasts(z)
    p=fc['line'].merge(v[v.group=='ten'],on='row',validate='1:1')
    assert len(p)==len(fc['line']) and (p.half_toto-p.toto).abs().max()<1.e-12
    compact(v,'B_previsioni')
    d=evaluate_intervals(z,v)
    save(d,'B_fasce_mese')
    summary(d)
    changes(fc)
