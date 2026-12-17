"""ET120–121, read locked predictions. No refitting or list backfills."""
from freeze import *
from scipy.stats import rankdata
def label():
    p=unpack('forecast_').merge(get('clock')[K+['month','prior','fallback']],on=K,validate='m:1')
    pos=get('positions')
    p=p.merge(pos,on=ID,how='left',validate='1:1')
    for s in ['target','held']:
        assert p[s].eq(True).sum()==pos[s].sum()
        p[s]=p[s].eq(True)
    db,meta=z.panel()
    out=[]
    for m in M:
        raw=z.carica(m);days=pd.DatetimeIndex(raw['dates']);names=pd.Index(raw['names'])
        for mo,a in p[p.market==m].groupby('month'):
            t=db[m,mo]
            a=a.copy()
            assert a.date.eq(t.dt).all() and len(a)==len(names)
            y=labels(t,raw,days,names)[names.get_indexer(a.ticker)]
            a['complete']=t.fit;a['end']=t.end;a['valid']=np.isfinite(y)
            a['up']=False;a['dn']=False;a['absolute']=False;a['alternate']=False;a['best']=False
            if t.fit:
                med=np.median(t.y[t.V]);diff=y-med
                a['up']=diff>=.05;a['dn']=diff<=-.05;a['absolute']=y>=.05
                a['alternate']=y>=np.nanmedian(y)+.05
                a['best']=y==np.nanmax(y)
            out.append(a)
    a=pd.concat(out,ignore_index=True)
    ref=pd.read_csv(P/'et99/out/scored_held.csv')
    b=a.merge(ref.loc[ref.scored,ID+['up']].rename(columns={'up':'ref'}),on=ID,validate='1:1')
    assert len(b)==340 and b.ref.eq(b.up).all()
    assert len(a)==120814
    a['orig10']=a.position.between(1,10);a['orig2']=a.position.between(1,2)
    a['orig5']=a.position.between(1,5)
    a['model10']=a.rep_p.between(1,10);a['model2']=a.rep_p.between(1,2)
    a['all10']=a.rk_p.between(1,10);a['all2']=a.rk_p.between(1,2)
    a['okrep']=a.rep&a.ok
    a['catalog']=True
    a['represented']=a.same_family&a.hist100
    a['rank_band']=np.select([a.orig2,a.orig5,a.orig10,a.rep,~a.hist100,a.same_family],
        ['1-2','3-5','6-10','11+','history_or_fresh','same_family'],default='other')
    pack(a[ID+['end','complete','valid','up','dn','alternate','absolute','best','target','held']],'outcome_')
    save(a[a.up][ID+['family_id','rank_band','position','ok','p','rk_p','rep_p','u109','f7','target','held','best','absolute']],'winners')
    return a
def auc(y,x):
    n=y.sum();l=len(y)
    if n==0 or n==l:return np.nan
    return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*(l-n))
def ap(y,x):
    if not y.any():return np.nan
    j=np.argsort(-x,kind='stable')
    v=y[j]
    end=np.r_[np.diff(x[j])!=0,True]
    positives=v.cumsum()[end]
    return np.dot(np.diff(np.r_[0,positives]),positives/np.flatnonzero(np.r_[False,end]))/sum(v)
def predictive(a):
    rows=[];tops=[]
    for (m,mo),g in a[a.complete].groupby(['market','month'],sort=False):
        for subset,h in [('all',g),('rep',g[g.rep])]:
            u=h[h.ok & h.valid]
            y=u.up.to_numpy();neg=u.dn.to_numpy();p=u.p.to_numpy()
            vol='rk_vol' if subset=='all' else 'rep_vol'
            sign=y|neg
            r=dict(market=m,month=mo,universe=subset,n=len(u),strong=y.sum(),rate=y.mean(),prob=p.mean(),cal=u.cal.mean(),
                auc=auc(y,p),ap=ap(y,p),auc_vol=auc(y,-u[vol].values),ap_vol=ap(y,-u[vol].values),
                auc_pvol=auc(y,u.pvol.values),auc_sign=auc(y[sign],u.sign.values[sign]),auc_dn=auc(neg,p),
                auc_abs=auc(u.absolute.values,p),auc_other=auc(u.alternate.values,p),
                auc_fresh=auc(y[u.fresh],p[u.fresh]),brier=np.mean((p-y)**2),base=np.mean((u.prior-y)**2),
                brier_vol=np.mean((u.pvol-y)**2),brier_cal=np.mean((u.cal-y)**2))
            methods={'model':'rk_p' if subset=='all' else 'rep_p','vol':vol}
            if subset=='rep':
                methods['orig']='position'
                r.update(auc_orig=auc(y,-u.position.values),ap_orig=ap(y,-u.position.values))
            for method,key in methods.items():
                for k in (2,10):
                    v=h[h[key].between(1,k)]
                    assert len(v)==k
                    n=v.valid.sum()
                    r[method+str(k)]=v.up.sum()/n if n else np.nan
                    tops.append(dict(market=m,month=mo,universe=subset,method=method,k=k,n=n,up=v.up.sum(),down=v.dn.sum(),
                        best=v.best.sum(),at_least_one=v.up.any(),absolute=v.absolute.sum(),families=v.family_id.nunique()))
            rows.append(r)
    f=pd.DataFrame(rows);t=pd.DataFrame(tops);save(f,'predictive_months');save(t,'top_months')
    scores=[];short=[]
    for period in ['2022','2024']:
        for keys,v in f[f.month>=period].groupby(['market','universe']):
            row=v.select_dtypes('number').mean().to_dict()
            row.update(market=keys[0],universe=keys[1],start=period,months=len(v),n_auc=v.auc.count(),n_sign=v.auc_sign.count(),
                events=v.strong.sum(),observations=v.n.sum(),bss=1-v.brier.mean()/v.base.mean())
            scores.append(row)
        for keys,v in t[t.month>=period].groupby(['market','universe','method','k']):
            row=dict(zip(['market','universe','method','k'],keys))
            row.update(start=period,months=len(v),n=v.n.sum(),up=v.up.sum(),down=v.down.sum(),best=v.best.sum(),
                months_hit=v.at_least_one.sum(),ppv=v.up.sum()/v.n.sum(),avg_families=v.families.mean())
            short.append(row)
    save(scores,'scores');save(short,'top');return f
def bands(f):
    b=[]
    for fam in ['all','rep','orig']:
        d={}
        for m in M:
            v=f[(f.market==m)&(f.universe==('all' if fam=='all' else 'rep'))].set_index('month')
            if fam=='orig':
                s=dict(auc_orig=v.auc-v.auc_orig,top10_orig=v.model10-v.orig10,top2_orig=v.model2-v.orig2)
            else:
                s=dict(auc=v.auc-.5,auc_vol=v.auc-v.auc_vol,brier_base=v.base-v.brier,brier_vol=v.brier_vol-v.brier,top10_vol=v.model10-v.vol10)
            d[m]=pd.DataFrame(s)
        a=pd.concat(d,axis=1).sort_index().dropna();x=a.values;n=len(x)
        for l in [6,3,12]:
            rng=np.random.default_rng(20261212)
            ids=(rng.integers(0,n,(12000,(n+l-1)//l,1))+np.arange(l))%n
            bs=np.vstack([x[idx].mean(1) for idx in np.array_split(ids.reshape(12000,-1)[:,:n],20)])
            sd=bs.std(0,ddof=1);mu=x.mean(0)
            q=np.quantile(np.max(abs((bs-mu)/np.where(sd>1e-14,sd,np.inf)),axis=1),.95)
            for i,(market,metric) in enumerate(a.columns):
                w=sd[i]*q if n>=24 and sd[i]>1e-14 else np.nan
                b.append(dict(family=fam,market=market,metric=metric,block=l,months=n,mean=mu[i],lo=mu[i]-w,hi=mu[i]+w))
    save(b,'intervals')
def flow(a):
    stages=['catalog','ok','hist100','represented','rep','okrep','orig10','orig5','orig2','u109','f7','target','held','model10','model2','all10','all2']
    trans=[('catalog','hist100'),('hist100','represented'),('represented','rep'),('catalog','rep'),('rep','orig10'),('orig10','orig5'),('orig5','orig2'),('orig2','u109'),('orig10','u109'),('u109','f7'),('f7','target'),('target','held'),('orig10','held'),('orig10','model10'),('orig2','model2'),('f7','model2'),('orig10','all10')]
    counts=[];moves=[];bands=[];fams=[]
    for (m,mo),g in a[a.complete].groupby(['market','month']):
        base=dict(market=m,month=mo)
        for k in stages:
            s=g[g[k]]
            counts.append(dict(**base,stage=k,lines=len(s),valid=s.valid.sum(),scored=(s.valid&s.ok).sum(),up=s.up.sum(),down=s.dn.sum(),
                best=s.best.sum(),months_hit=s.up.any(),abs_up=s.absolute.sum(),med_all=s.alternate.sum(),also_positive5=(s.up&s.absolute).sum()))
            wf=set(g.loc[g.up,'family_id'])
            fams.append(dict(**base,stage=k,strong_families=len(wf),present=len(wf&set(s.family_id)),actually_up=s.loc[s.up,'family_id'].nunique()))
        for i,j in trans:
            x=g[g[i]&~g[j]];y=g[~g[i]&g[j]]
            moves.append(dict(**base,source=i,dest=j,lost=x.up.sum(),gained=y.up.sum(),kept=(g[i]&g[j]&g.up).sum(),
                removed=x.valid.sum(),added=y.valid.sum(),drop_down=x.dn.sum(),add_down=y.dn.sum(),lost_best=x.best.sum(),gain_best=y.best.sum()))
        for k,s in g.groupby('rank_band'):
            bands.append(dict(**base,band=k,lines=len(s),valid=s.valid.sum(),up=s.up.sum(),down=s.dn.sum(),best=s.best.sum(),
              final_up=(s.up&s.held).sum(),model10_up=(s.up&s.model10).sum()))
    for name,rows,keys in [('stages',counts,['stage']),('moves',moves,['source','dest']),('families',fams,['stage']),('rank_bands',bands,['band'])]:
        b=pd.DataFrame(rows);save(b,name+'_monthly')
        save(b.drop(columns='month').groupby(['market']+keys,sort=False).sum().reset_index(),name)
    rows=[]
    for m,v in a.groupby('market'):
        s=v[v.complete]
        rows.append(dict(market=m,calendar=v.month.nunique(),complete=s.month.nunique(),catalog=v.ticker.nunique(),
             total=len(v),pred=v.ok.sum(),any_pred=v[v.ok].ticker.nunique(),possible=len(s),valid=s.valid.sum(),scored=(s.valid&s.ok).sum(),
             no_prediction=(s.valid&~s.ok).sum(),unpredicted_winners=(s.up&~s.ok).sum(),rep_without_history=(s.rep&~s.hist100).sum(),
             reps_missing_model=(s.rep&~s.ok).sum(),fallback_months=s.loc[s.fallback,'month'].nunique(),distinct_winners=s.loc[s.up,'ticker'].nunique()))
    save(rows,'coverage')
if __name__=='__main__':
    a=label();flow(a);bands(predictive(a))
