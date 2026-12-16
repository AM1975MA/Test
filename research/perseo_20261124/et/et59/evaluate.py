"""Paired monthly accounting, mechanism diagnostics and descriptive simultaneous intervals."""
from common59 import *
CONTRASTS=[
('access','D191','D191_A0H2'),('early','D191','D191_A1H1'),('history','D191_A1H1','D191_A1H0'),
('locF','F191_LOCAL','F191'),('locD','D191_LOCAL','D191'),
('clean','CLEAN','F191'),('placebo','CLEAN','AVG_P'),
('catalog','CAT','F159'),('rank','RANK','CAT'),('pair','PAIR','RANK'),('cal','F191','PAIR')]
OTHER=[('total','F191','F159'),('calendar','D191','F191'),('models','D191_A0H0','F191'),('opening','D191_A1H0','D191_A0H0'),
       ('access159','D159','D159_A0H2'),('early159','D159','D159_A1H1'),('history159','D159_A1H1','D159_A1H0')]
for key in ['F159','D159','F191','D191']:
    for mode in ('LOCAL','OUT','BAL'):
        if (key+'_'+mode,key) not in [(a,b) for _,a,b in CONTRASTS]:
            OTHER.append((key+'_'+mode,key+'_'+mode,key))
def pred():
    res=[]
    p=pd.read_pickle(TMP/'adjusted.pkl')
    for m in M:
        for key in ['F159','D159','F191','D191']:
            names=[key]+[key+'_'+x for x in ('LOCAL','OUT','BAL')]
            q=p[(p.market==m)&p.rule.isin(names)&p.calibrated&p.net.notna()&(p.date>=FIRST)&(p.date<END)]
            t=q[q.groupby('date').rule.transform('nunique')==4].copy()
            assert (t.groupby('date').net.nunique()==1).all()
            for rule,g in t.groupby('rule'):
                v=g.net;ok=(v>0).astype(float);b=(g.prob-ok)**2;err=(g['mean']-v)**2
                res.append(dict(market=m,base=key,rule=rule,n=len(g),months=g.date.dt.to_period('M').nunique(),mean_prob=g.prob.mean(),observed=ok.mean(),wins=ok.sum(),raw=g.pred.mean(),adjusted=g['mean'].mean(),realized=v.mean(),brier=b.mean(),brier_diff=b.mean()-.25,mse=err.mean(),mse_zero=(v**2).mean(),mse_raw=((g.pred-v)**2).mean(),mse_diff=err.mean()-(v**2).mean(),accepted=g.accepted.sum()))
    save59(res,'predictive')
def raw(m):
    x=pd.read_csv(OUT/f'accounts_{m}.csv')
    assert len(x)==35*6 and x.error.max()<2.e-6
    v=pd.read_csv(TMP/f'{m}_nav.csv.gz',parse_dates=['date'])
    a=pd.read_csv(OUT/f'aliases_{m}.csv')
    q=pd.read_csv(OUT/f'plans_{m}.csv',parse_dates=['date'])
    q=q[q.date.ge(FIRST)&q.date.lt(END)]
    data={};allrows=[]
    for (fee,lag),g in v.groupby(['bps','lag']):
        nav=g.pivot(index='date',columns='account',values='nav').loc['2022':]
        assert nav.notna().all().all() and (nav>0).all().all() and nav.index[-1]==END
        first=nav.groupby(nav.index.to_period('M')).first()
        ret=np.log(first.shift(-1)/first).iloc[:-1]
        assert len(ret)==58 and np.allclose(ret.sum(),np.log(nav.iloc[-1]/nav.iloc[0]),atol=1.e-11,rtol=0.)
        j=ret[a.account].copy();j.columns=a.rule
        j['AVG_P']=j[['P1','P2','P3']].mean(axis=1)
        data[fee,lag]=j
        allrows.append(j.reset_index().rename(columns={'date':'month'}).assign(bps=fee,lag=lag,market=m))
    save59(pd.concat(allrows),'monthly_'+m)
    return data,x[x.year==2022].set_index(['rule','bps','lag']),q
def compare():
    effects=[];changes=[];rows=[];X=[];names=[]
    for m in M:
        dat,stats,plans=raw(m)
        for label,a,b in CONTRASTS+OTHER:
            vals=dat[15,0][a]-dat[15,0][b]
            r=dict(market=m,contrast=label,rule=a,ref=b,annual_log=12*vals.mean(),ex_top3=12*np.sort(vals)[:-3].mean(),positive=(vals>1.e-9).sum(),negative=(vals< -1.e-9).sum(),best_month=vals.max(),worst_month=vals.min())
            if b!='AVG_P':
                def diff(col,fee=15,lag=0):return stats.loc[(a,fee,lag),col]-stats.loc[(b,fee,lag),col]
                r.update(cagr_delta=diff('cagr'),stress30=diff('cagr',30),stress_lag=diff('cagr',15,1),mdd_delta=diff('mdd'))
                r['economic']=r['cagr_delta']>=.005 and r['stress30']>=0 and r['stress_lag']>=0 and r['mdd_delta']>=-.01
                A=plans[plans.rule.eq(a)].set_index('date');B=plans[plans.rule.eq(b)].set_index('date')
                def changed(cols):return (A[cols].fillna('')!=B[cols].fillna('')).any(axis=1)
                ch=changed(AB)
                r.update(plans=ch.sum(),months=A.index[ch].to_period('M').nunique(),proposals=changed(['suggested_a','suggested_b']).sum())
                for dt in A.index[ch]:
                    c=dict(market=m,contrast=label,rule=a,ref=b,date=dt)
                    for g,prefix in [(A,'new_'),(B,'old_')]:
                        c.update({prefix+col:g.at[dt,col] for col in ['a','b','score','prob','pred','net','guard','accepted','suggested_a','suggested_b']})
                    changes.append(c)
            for fee,lag in dat:
                z=dat[fee,lag][a]-dat[fee,lag][b]
                effects.extend(dict(market=m,contrast=label,month=dt,bps=fee,lag=lag,log_delta=v) for dt,v in z.items() if abs(v)>1.e-12)
            if (label,a,b) in CONTRASTS:X.append(vals.values);names.append((m,label))
            rows.append(r)
    save59(changes,'differences');save59(effects,'contributions')
    X=np.stack(X,axis=1)
    assert X.shape==(58,33)
    bands=[]
    for L in (6,3,12):
        rng=np.random.default_rng(591216+L)
        start=rng.integers(0,58,(12000,(57+L)//L))
        ix=(start[:,:,None]+np.arange(L)).reshape(12000,-1)[:,:58]%58
        d=X[ix].mean(axis=1)*12;obs=X.mean(axis=0)*12
        se=d.std(axis=0,ddof=1)
        ok=se>1.e-10
        t=np.abs((d[:,ok]-obs[ok])/se[ok])
        crit=np.quantile(t.max(axis=1),.95)
        for j,(m,k) in enumerate(names):
            bands.append(dict(market=m,contrast=k,block=L,annual_log=obs[j],sd=se[j],constant=not ok[j],critical=crit,lower=obs[j]-se[j]*crit if ok[j] else np.nan,upper=obs[j]+se[j]*crit if ok[j] else np.nan))
    save59(bands,'intervals')
    a=pd.DataFrame(rows)
    for m,g in a.groupby('market'):
        z=g.set_index('contrast')
        for c in ('annual_log','cagr_delta','stress30','stress_lag','mdd_delta'):
            assert abs(z.loc[['catalog','rank','pair','cal'],c].sum()-z.at['total',c])<1.e-10
            assert abs(z.loc[['models','opening','history','early'],c].sum()-z.at['calendar',c])<1.e-10
    save59(a,'comparisons')
def overlap():
    # Distinguish available training origins from their actual use in rolling F191 fits.
    q=pd.read_csv(OUT/'origins.csv',parse_dates=['date','maturity'])
    coef=pd.read_csv(O/'rank_fit_191.csv').query("method=='list'")
    cal=pd.read_csv(OUT/'availability.csv')
    scored=set(cal[cal.F&(cal.universe==191)].date.str[:7])
    logs=[]
    for n,g in q.groupby('eu'):
        a=g.copy();a['use']=0;a['scored']=0
        for t in coef.itertuples():
            sel=a.date.dt.strftime('%Y-%m').between(t.first,t.last)
            assert a.loc[sel,'maturity'].max()<pd.Timestamp(t.month)
            a.loc[sel,'use']+=1
            if t.month in scored:a.loc[sel,'scored']+=1
        for typ,mask,w in [('available',a.n_tr.gt(0),1),('fit',a.use.gt(0),1),('score',a.scored.gt(0),1),('repeats',a.use.gt(0),a.use)]:
            v=a[['n_tr','n_eu_on_tr_date','same_start','matched','same_y','same_features','added','removed']].mul(w,axis=0)[mask].sum()
            logs.append(dict(eu=n,basis=typ,dates=mask.sum(),**v.to_dict()))
    save59(logs,'use')
if __name__=='__main__':pred();compare();overlap()
