"""ET176 · Esiti degli scarti, finestre e scomposizione dei conti."""
from freeze import rd,D,K,M,save,carica,loadfiles
import numpy as np,pandas as pd
def read(n):return rd(D/(n+'.csv'))
def realized(d,t0,t1,a,b):
    if pd.isna(t1):return np.nan,np.nan
    i,j=pd.DatetimeIndex(d['dates']).get_indexer([t0,t1])
    ids=pd.Index(d['names']).get_indexer([a,b])
    assert ids.min()>=0 and 0<=i<j
    op=d['open'][[i,j]][:,ids];vol=d['volume'][[i,j]][:,ids]
    valid=((op>0)&np.isfinite(op)&(vol>0)&np.isfinite(vol)).all(0)
    return np.where(valid,op[1]/op[0]-1,np.nan)
def run():
    p=read('plans');w=read('windows')
    y=loadfiles('outcome',K+['end','complete','valid']).set_index(K).sort_index()
    old=rd('et174/balance_plan.csv').set_index(['m','date','fav','mate'])
    pairs=[];alerts=[];metrics=[];stats=[];at=[];year=[];burden=[]
    for m in M:
        d=carica(m);nav=rd(D/f'nav_{m}.csv.gz').query("scenario=='base' & date>='2024-01-01'")
        orders=rd(D/f'eseguiti_{m}.csv.gz').query("scenario=='base' & date>='2024-01-01'")
        pts=nav.pivot(index='date',columns='arm',values='nav').sort_index()
        daylog=np.log(pts).diff().shift(-1).iloc[:-1]
        A=nav.query("arm=='A'").set_index('date').iloc[:-1].A_direction!=0
        B=nav.query("arm=='B'").set_index('date').iloc[:-1].B_cut
        timeline=nav.query("arm=='UNICA'").set_index('date')
        native=timeline.index[timeline.event.astype(bool)]
        origin=pd.Series(native,index=native).reindex(A.index,method='ffill')
        played=set(origin[A])
        assert played.issubset(set(p[(p.m==m)&(p.A!=0)].date))
        cap=nav.query("arm=='B'").set_index('date')
        cut_on=(cap.before_cut>0)&((cap.A+cap.B)>0)&cap.B_cut
        episodes=int((B&~B.shift(fill_value=False)).sum())
        mode=pd.Series(np.select([A&B,A,B],['AB','A','B'],'none'),index=A.index)
        for k,r in pts.items():
            f=orders[orders.arm==k];yrs=(pd.Timestamp(r.index[-1])-pd.Timestamp(r.index[0])).days/365.2425
            costs=f.fee.groupby(f.date).sum().reindex(daylog.index,fill_value=0)/r.iloc[:-1]
            # Arithmetic add-back of paid expenses. Diagnostic with realized quantities held fixed.
            adjusted=np.log(np.exp(daylog[k])+costs)
            burden.append(dict(m=m,arm=k,fee_annual=costs.sum()/yrs,net_cagr=np.expm1(daylog[k].sum()/yrs),
                      static_before=np.expm1(adjusted.sum()/yrs)))
            for label,start,stop in [('2024','2024','2025'),('2025','2025','2026'),('2026','2026','2026-11'),('24m','2024','2026')]:
                i=r.loc[start:].index[0];j=r.loc[stop:].index[0]
                years=(pd.Timestamp(j)-pd.Timestamp(i)).days/365.2425
                year.append(dict(m=m,arm=k,part=label,start=i,end=j,ret=r[j]/r[i]-1,cagr=(r[j]/r[i])**(1/years)-1))
        for key,z in daylog.groupby(mode):
            v=z.sub(z.UNICA,axis=0).sum()
            at.append(dict(m=m,signal=key,n=len(z),total_unica=z.UNICA.sum(),A=v.A,B=v.B,AB=v.AB,interaction=v.AB-v.A-v.B))
        for r in p[p.m==m].itertuples():
            t=y.loc[m,r.date,r.fav];u=y.loc[m,r.date,r.mate]
            assert t.complete==u.complete
            if t.complete:assert t.end==u.end
            f,b=realized(d,r.date,t.end,r.fav,r.mate) if t.complete else (np.nan,np.nan)
            assert np.isfinite(b-f)==(t.complete and t.valid and u.valid)
            m2=-old.loc[m,r.date,r.fav,r.mate].spread2
            actual=b-f;ok=np.isfinite([r.pred,actual,m2]).all()
            pairs.append(dict(m=m,date=r.date,month=r.date[:7],fav=r.fav,mate=r.mate,end=t.end,
                complete=t.complete,observed=ok,played=r.date in played,pred=r.pred,m2=m2,actual=actual,A=r.A,hurdle=r.hurdle,
                shift=.1*(r.A*actual-abs(r.A)*r.hurdle),rmse2=(r.pred-actual)**2,
                null2=actual**2,m22=(m2-actual)**2))
        for r in w[w.m==m].itertuples():
            f,b=realized(d,r.date,r.end,r.a,r.b)
            h=pts.loc[r.end]/pts.loc[r.date]-1
            g=np.log1p(h)
            idx=(A.index>=r.date)&(A.index<r.end)
            assert idx.sum()==r.days
            alerts.append(dict(played=bool(cut_on.iloc[:-1][idx].any()),effective_overlap=bool((A[idx]&B[idx]).any()),m=m,date=r.date,end=r.end,plan=r.plan,days=r.days,available=r.available,B=r.B,
                 has_A=r.plan in set(p[(p.m==m)&(p.A!=0)].date),unica=h.UNICA,cut=h.B,
                 diff=g.B-g.UNICA,valid=np.isfinite(b-f),both_down=(f<0 and b<0),both_up=(f>0 and b>0)))
        v=pd.DataFrame(pairs);v=v[v.m==m];g=v[v.observed];sel=g[g.A!=0];z=sel.A*sel.actual
        real=sel[sel.played];u=real.A*real.actual
        metrics.append(dict(played=len(played),mature=len(real),hits_real=(u>0).sum(),cover_real=(u>real.hurdle).sum(),
                 predicted_real=(.1*(real.pred.abs()-real.hurdle)).mean(),net_real=real['shift'].mean(),m=m,plans=len(v),forecast=v.pred.notna().sum(),valid=len(g),
                 n_actions=v.A.ne(0).sum(),to_mate=v.A.eq(1).sum(),to_fav=v.A.eq(-1).sum(),
                 eligible=len(sel),correct=(z>0).sum(),cover=(z>sel.hurdle).sum(),
                 predicted_net=(.1*(sel.pred.abs()-sel.hurdle)).mean(),actual_net=sel['shift'].mean(),hit=(g.pred*g.actual>0).sum(),
                 cost_median=v.hurdle.median(),rmse=np.sqrt(g.rmse2.mean()),zero=np.sqrt(g.null2.mean()),m2=np.sqrt(g.m22.mean())))
        v=pd.DataFrame(alerts);v=v[v.m==m]
        for k,z in [('cut',v[v.B==1]),('normal',v[(v.B==0)&v.available]),('missing',v[~v.available]),('all',v)]:
            a=z[z.valid];h=z[z.unica>0];loss=z[z.unica<0]
            stats.append(dict(episodes=episodes if k=='cut' else np.nan,playing=z.played.sum(),overlap=z.effective_overlap.sum(),m=m,segment=k,n=len(z),days=z.days.sum(),also_A=z.has_A.sum(),negative=len(loss),
                positive=len(h),flat=z.unica.eq(0).sum(),avg=z.unica.mean(),valid=len(a),
                down=a.both_down.sum(),up=a.both_up.sum(),saved=loss['diff'].sum(),missed=h['diff'].sum(),
                total=z['diff'].sum(),winning=z['diff'].gt(1.e-10).sum()))
        assert abs(v['diff'].sum()-(daylog.B-daylog.UNICA).sum())<1.e-10
    for name,obj in [('pairs',pairs),('weekly',alerts),('diagnosis_A',metrics),('diagnosis_B',stats),
            ('attribution',at),('years',year),('friction',burden)]:save(obj,name+'.csv')
if __name__=='__main__':run()
