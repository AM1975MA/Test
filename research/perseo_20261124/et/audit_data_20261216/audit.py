"""AD01, fresh calculations from archived outcomes. No Perseo libraries imported."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

HERE=Path(__file__).resolve().parent
ET=HERE.parent
OUT=HERE/'out'
OUT.mkdir(exist_ok=True)
MARKETS=('USA','EU','TR')
M=pd.period_range('2022-01','2026-10',freq='M').astype(str)
B=12000
SEED=20261216
def get(name,study=55):
    return pd.read_csv(ET/f'et{study}/out/{name}.csv',float_precision='round_trip')
def save(rows,name):
    f=pd.DataFrame(rows)
    f.to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
    return f
def panel(x,k):
    assert not x.duplicated(k+['month']).any()
    assert x.groupby(k).month.agg(lambda s: sorted(s)==list(M)).all()
def blocks(n,l):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,l]))
    starts=rng.integers(n,size=(B,(n+l-1)//l))
    ix=(starts[:,:,None]+np.arange(l))%n
    return ix.reshape(B,-1)[:,:n]
def bands(v,labels,name):
    """Single step standardized max; test by paired months, not by ticker."""
    v=np.asarray(v,dtype=float).T
    assert np.isfinite(v).all() and len(v)>=24
    n=len(v); est=v.mean(0); rows=[]
    for l in (6,3,12):
        boot=v[blocks(n,l)].mean(1)
        sd=boot.std(0,ddof=1)
        mask=(sd>1e-14)&(np.ptp(v,axis=0)>1e-14)
        mx=np.max(abs((boot[:,mask]-est[mask])/sd[mask]),axis=1)
        crit=np.quantile(mx,.95)
        for j,meta in enumerate(labels):
            x=est[j]; half=crit*sd[j] if mask[j] else np.nan
            p=(1+sum(mx>=abs(x/sd[j])))/(B+1) if mask[j] else np.nan
            rows.append(dict(**meta,block=l,months=n,contrasts=len(labels),estimate=x,
                 lower=x-half,upper=x+half,critical=crit,p_max=p,
                 band_halfwidth=half,point_low=2*x-np.quantile(boot[:,j],.975),
                 point_high=2*x-np.quantile(boot[:,j],.025)))
    return save(rows,name)

def comparisons():
    vals=[]; tags=[]
    def add(m,k,a,b,x):
        tags.append(dict(market=m,metric=k,model=a,ref=b))
        vals.append(np.asarray(x))
    f=get('forecasts').sort_values('month')
    panel(f,['market','group','model'])
    assert len(f)==928 and (f.until<f.date).all() and (f.date<f.end).all()
    assert f.w.between(0,.5).all() and f.prob.between(0,1).all()
    assert ((f.net>0)==f.event).all()
    for c,new in [('mse',(f.pred-f.net)**2),('brier',(f.prob-f.event)**2),
                  ('loss',(f.D*((f.D>0).astype(float)-2*f.w))**2)]:
        np.testing.assert_allclose(f[c],new,atol=1e-13,rtol=0)
        f[c]=new
    earlier=get('forecasts',46)
    key=['market','month','rule']
    x=f[(f.group=='BASE')&f.model.str.startswith('P')].copy()
    x['rule']=x.model.str[1:]; x=x.set_index(key)
    fields=['D','net','event','w','pred','prob','loss','mse','brier']
    np.testing.assert_allclose(x[fields],earlier.set_index(key).loc[x.index,fields],rtol=0,atol=1e-12)
    logs=[]; predictions=[];hist=[]
    for (m,group),s in f.groupby(['market','group']):
        z={k:v.reset_index(drop=True) for k,v in s.groupby('model')}
        a=z['LBON']; b=z['LKX']
        assert all(s.groupby('month')[c].nunique().eq(1).all() for c in ('date','end','fav','other','D','event','net'))
        # Baselines use pre-2022 outcomes too. Episodes were generated with the same prior state.
        e=get('episodes',35).query('market==@m')
        old=e.pivot(index='month',columns='rule',values='logret')
        delta=old['90_10']-old['Solo']
        delta=delta.mask(delta.abs()<=1e-12,0.)
        prev=pd.DataFrame(dict(end=e.groupby('month').end.first(),net=delta))
        prev=prev[prev.index<'2022-01']
        pool=pd.concat([prev,a.set_index('month')[['end','net']]])
        p0=[];d0=[]
        for o in a.itertuples():
            past=pool[pool.end<o.date].net.dropna()
            p0.append((past>0).mean());d0.append(past.mean())
            hist.append(dict(market=m,group=group,month=o.month,n=len(past),last=pool.loc[past.index].end.max(),avg=d0[-1],freq=p0[-1]))
        for r,v in z.items():
            predictions.append(dict(market=m,group=group,model=r,n=len(v),events=int(v.event.sum()),
                mean_prob=v.prob.mean(),brier=v.brier.mean(),brier_skill_50_pct=100*(1-v.brier.mean()/.25),
                brier_skill_history_pct=100*(1-v.brier.mean()/np.mean((v.event-p0)**2)),
                mse=v.mse.mean(),r2_zero_pct=100*(1-v.mse.mean()/np.mean(v.net**2)),
                r2_history_pct=100*(1-v.mse.mean()/np.mean((v.net-d0)**2)),
                prob_hits=int(((v.prob>.5)==v.event).sum()),zero_class_hits=int((v.event==0).sum()),
                spearman=spearmanr(v.pred,v.net).statistic,et37=v.loss.mean(),mean_weight=v.w.mean()))
            if group=='BASE':
                add(m,'MSE',r,'zero',v.net**2-v.mse)
                add(m,'Brier',r,'0.5',.25-v.brier)
        for k in ('loss','mse','brier'):
            diff=b[k]-a[k]
            if group=='BASE':add(m,k,'LBON','LKX',diff)
            logs.append(dict(market=m,group=group,metric=k,n=len(a),control=b[k].mean(),value=a[k].mean(),
                 skill_pct=100*diff.sum()/b[k].sum(),early_pct=100*diff[:24].sum()/b[k][:24].sum(),
                 late_pct=100*diff[24:].sum()/b[k][24:].sum(),wins=int((diff>0).sum()),
                 best=a.month[diff.idxmax()],worst=a.month[diff.idxmin()],diff_no3=diff.sum()-diff.nlargest(3).sum()))
    save(predictions,'prediction');save(logs,'credit');save(hist,'expanding')
    mo=get('months')
    ac=get('accounts').query('year==2022').copy()
    panel(mo,['market','group','model'])
    np.testing.assert_allclose(np.log1p(mo.ret),mo.logret,rtol=0,atol=1e-13)
    for t in (mo,ac):
        t['rule']=np.where(t.group=='BASE',t.model,t.group+'_'+t.model)
    ctr=[]; stress=[]; yearly=[]; drops=[]
    for m in MARKETS:
        log=mo[mo.market==m].pivot(index='month',columns='rule',values='logret').loc[M]
        w=ac[ac.market==m].set_index(['rule','scenario']).sort_index()
        base=sorted([u for u in log if '_' not in u])
        pairs=[('LBON','LKX')]+[(r,c) for c in ['UNICA','E14'] for r in base if r!=c]
        if m=='EU':
            pairs+=[(r,'E14') for r in log if '_' in r]+[(g+'_LBON',g+'_LKX') for g in ['S175','S191']]
            pairs+=[(g+'_'+r,g+'_E14') for g in ['S175','S191'] for r in ['LKX','LBON']]
            pairs+=[('S191_E14','S175_E14'),('N2_E14','S191_E14'),('N7_E14','S191_E14')]
        for r,c in pairs:
            dx=100*(log[r]-log[c])
            if r in base and c in base:add(m,'log_pp_annual',r,c,12*dx)
            aa=w.loc[r];bb=w.loc[c];assert aa.index.equals(bb.index) and len(aa)==6
            tag=dict(market=m,model=r,ref=c)
            dc=100*(aa.cagr-bb.cagr);dm=100*(aa.mdd-bb.mdd)
            for sc in aa.index:
                stress.append(dict(**tag,scenario=sc,dcagr_pp=dc[sc],dmdd_pp=dm[sc],cagr_pct=100*aa.cagr[sc],mdd_pct=100*aa.mdd[sc]))
            three=dx.nlargest(3)
            row=dict(**tag,cagr_pct=100*aa.cagr.base,ref_pct=100*bb.cagr.base,dcagr_pp=dc.base,
                mdd_pct=100*aa.mdd.base,dmdd_pp=dm.base,stress_min_pp=dc.drop('base').min(),worst_stress=dc.drop('base').idxmin(),
                worst_dmdd_pp=dm.min(),sum_log_pp=dx.sum(),annual_log_pp=dx.mean()*12,early_log_pp=dx[:24].sum(),late_log_pp=dx[24:].sum(),
                win_months=int((dx>1e-9).sum()),different_months=int((abs(dx)>1e-9).sum()),
                best_month=dx.idxmax(),worst_month=dx.idxmin(),best3='/'.join(three.index),
                no1_log_pp=dx.sum()-dx.max(),no3_log_pp=dx.sum()-three.sum(),diff_no_worst=dx.sum()-dx.min(),
                screen_partial=bool(dc.base>=.5 and dc.drop('base').min()>=0 and dm.min()>=-1 and dx.sum()>three.sum()))
            ctr.append(row)
            for d,ret in dx.items():
                drops.append(dict(**tag,month=d,log_pp=ret,remaining_log_pp=dx.sum()-ret,top3=d in three.index))
            for year,x in dx.groupby(dx.index.str[:4]):
                yearly.append(dict(**tag,year=year,n=len(x),ret_pct=100*np.expm1(log.loc[x.index,r].sum()),
                    ref_pct=100*np.expm1(log.loc[x.index,c].sum()),log_pp=x.sum(),others_pp=dx.sum()-x.sum()))
    save(ctr,'economics');save(stress,'stress');save(yearly,'years');save(drops,'months')
    result=bands(vals,tags,'simultaneous')
    print('AD01',len(tags),'contrasts',len(vals[0]),'months')
    print(result.groupby('block').agg(positive=('lower',lambda u:(u>0).sum()),negative=('upper',lambda u:(u<0).sum())))

def selection():
    """Frozen trajectories. Symmetric splits for diagnostics only, no refitting."""
    old=get('monthly',46).query('month>="2022-01"')
    new=get('months').query('group=="BASE"')
    ctrl=['UNICA','E14','90_10','Solo']
    runs=[]; ranks=[]; cases=[]; sources=[]
    for m in MARKETS:
        v=old[old.market==m].pivot(index='month',columns='rule',values='logret').loc[M]
        u=new[new.market==m].pivot(index='month',columns='model',values='logret').loc[M]
        np.testing.assert_allclose(v[['E14','UNICA','KX','BON']],u[['E14','UNICA','PKX','PBON']],atol=1e-12,rtol=0)
        v=v.join(u[['LBON','LKX']])
        assert v.shape==(58,29) and not v.isna().any().any()
        for r in v:
            sources.append(dict(market=m,rule=r,log_annual=1200*v[r].mean(),first_annual=1200*v[r][:24].mean(),last_annual=1200*v[r][24:].mean()))
        assert (v.LX-v.LKX).abs().max()<1e-12
        # Identical local KX carries a second name in ET46. Count it once.
        d=v.drop(columns='LX')
        assert all((d[a]-d[b]).abs().max()>1e-12 for a,b in combinations(d,2))
        for family,cols in [('unique24',sorted(set(d)-set(ctrl))),('all28',sorted(d)),('focus4',['KX','BON','LKX','LBON'])]:
            y=v[cols].to_numpy()
            train=y[:24].mean(0);test=y[24:].mean(0)
            for i,r in enumerate(cols):
                ranks.append(dict(market=m,family=family,rule=r,rank22_23=rankdata(-train)[i],
                    rank24_26=rankdata(-test)[i],early_e14_pp=1200*(train[i]-v.E14[:24].mean()),
                    late_e14_pp=1200*(test[i]-v.E14[24:].mean())))
            choose=int(train.argmax());chunks=np.array_split(np.arange(58),10)
            folds=[]
            for sub in combinations(range(10),5):
                idx=np.concatenate([chunks[j] for j in sub])
                rest=np.setdiff1d(np.arange(58),idx)
                a=y[idx].mean(0);b=y[rest].mean(0)
                k=int(a.argmax())
                folds.append(dict(market=m,family=family,blocks='-'.join(str(j+1) for j in sub),n=len(idx),winner=cols[k],
                       rank_test=rankdata(-b)[k],below_median=int(b[k]<np.median(b)),equal_median=int(b[k]==np.median(b)),
                       train_minus_median_pp=1200*(a[k]-np.median(a)),test_minus_median_pp=1200*(b[k]-np.median(b))))
            cases+=folds
            group=pd.DataFrame(folds)
            runs.append(dict(market=m,family=family,candidates=len(cols),first_winner=cols[choose],
               rank_late=rankdata(-test)[choose],late_winner=cols[test.argmax()],rank_corr=spearmanr(train,test).statistic,
               early_e14_pp=1200*(train[choose]-v.E14[:24].mean()),late_e14_pp=1200*(test[choose]-v.E14[24:].mean()),
               folds=len(folds),below_median=group.below_median.sum(),below_pct=100*group.below_median.mean(),
               ties=group.equal_median.sum(),winners=group.winner.nunique(),
               train_median_gap=group.train_minus_median_pp.median(),test_median_gap=group.test_minus_median_pp.median()))
    save(sources,'paths29');save(cases,'splits');save(ranks,'ranks_period')
    print(save(runs,'selection').round(3).to_string(index=False))

def native():
    root=ET/'et55/tables'
    nav=pd.read_csv(root/'native_nav.csv.gz',parse_dates=['date'])
    tr=pd.read_csv(root/'native_orders.csv.gz')
    assert not nav.duplicated(['market','date']).any()
    checks=[]
    for m in MARKETS:
        x=nav[nav.market==m].set_index('date').drop(columns='market').sort_index()
        ref=get('native_'+m)
        for key in x:
            n,fee,lag=key.split('_')
            for yr in (2020,2022):
                v=x.loc[str(yr):,key]
                assert v.notna().all() and (v>0).all()
                rate=(v.iloc[-1]/v.iloc[0])**(365.2425/(v.index[-1]-v.index[0]).days)-1
                dd=(v/v.cummax()-1).min()
                o=tr[(tr.market==m)&(tr.n==n)&(tr.bps==int(fee))&(tr.lag==int(lag))&(tr.date>=str(yr))]
                if n in set(ref.n.astype(str)):
                    a=ref[(ref.n.astype(str)==n)&(ref.bps==int(fee))&(ref.lag==int(lag))&(ref.year==yr)]
                    assert len(a)==1
                    np.testing.assert_allclose([rate,dd],a[['cagr','mdd']].values[0],rtol=0,atol=1e-11)
                checks.append(dict(market=m,catalog=n,fee_bp=fee,lag=lag,year=yr,n_orders=len(o),cagr_pct=rate*100,mdd_pct=dd*100))
    save(checks,'native')
    rows=[]
    for n in ('159','175','191','D159','D191'):
        p=get('proposals_'+n).query('date >= "2022-01"')
        d=get('plans_'+n)
        d=d[d.date.between('2022-01','2026-11')]
        x=p.merge(d[['date','market','accepted','changed','a','b','proposed_a','proposed_b']],on=['market','date'],suffixes=('','_plan'),validate='1:1')
        assert len(x)==len(p)
        for m,g in x.groupby('market'):
            mature=g.dropna(subset=['net'])
            cal=mature[mature.calibrated]
            accepted=mature[mature.accepted]
            rows.append(dict(market=m,catalog=n,n=len(g),mature=len(mature),calibrated_mature=len(cal),
                wins=int((mature.net>0).sum()),mean_net_log_pp=100*mature.net.mean(),
                n_accepted=int(g.accepted.sum()),n_applied=int((((g.a==g.a_plan)&(g.b==g.b_plan))|((g.b==g.a_plan)&(g.a==g.b_plan))).sum()),
                n_accepted_mature=len(accepted),wins_accepted=int((accepted.net>0).sum()),
                mean_accepted_log_pp=100*accepted.net.mean(),brier_cal=((cal.prob-(cal.net>0).astype(float))**2).mean(),
                rank_net=spearmanr(mature.pred,mature.net).statistic,
                forecast_MSE_vs_zero_pct=100*(1-((mature.pred-mature.net)**2).sum()/mature.net.pow(2).sum()),
                match_proposed=int((((g.proposed_a==g.a)&(g.proposed_b==g.b))|((g.proposed_a==g.b)&(g.proposed_b==g.a))).sum())))
    save(rows,'proposals')
    # Correct identities for interpretations of rejected offers, preserving the original decisions.
    detail=[]
    for n in ('159','175','191','D159','D191'):
        t=get('proposals_'+n).query('date >= "2022-01"').rename(columns={'a':'offer_a','b':'offer_b'})
        d=get('plans_'+n)
        j=t.merge(d[['date','market','a','b','accepted','guard','changed']],on=['date','market'],validate='1:1')
        detail.append(j.assign(catalog=n)[['catalog','market','date','end','offer_a','offer_b','a','b','accepted','guard','changed','net']])
    save(pd.concat(detail),'offers_reconciled')
    case=tr.query('market=="TR" and n=="191" and "2023-12-04"<=date<"2024" and ticker=="IE00B42NKQ00"')
    save(case,'december_tr')
    print(pd.DataFrame(rows).round(3).to_string(index=False))
if __name__=='__main__':
    comparisons()
    selection()
    native()
