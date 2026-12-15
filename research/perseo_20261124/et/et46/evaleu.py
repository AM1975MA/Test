from europe import *
def case(job):
    method,univ,omit=job
    c=setup51();tag=dict(method=method,universe=univ,omit=omit or '-')
    t,details=build(method,univ,omit)
    ac=[];mo=[];yr=[];orders=[];nav=[]
    for sc in (['base'] if omit else STRESS):
        x=simulate(c,t,c.dist,sc)
        if sc=='base':assert np.max(abs(x.nav[:c.start+1]-c.o.unit.nav[:c.start+1]))<1e-6
        for y in [2020,2022,2024]:
            ac.append(dict(**tag,scenario=sc,year=y,capital=x.nav[-1],**stats(x,y)))
        if sc!='base':continue
        lr=monthly(x);assert len(lr)==58
        assert abs(np.expm1(lr.sum()*365.2425/(c.days[-1]-c.days[c.start]).days)-stats(x)['cagr'])<1e-10
        mo=[dict(**tag,month=MONTH[24+i],logret=r) for i,r in enumerate(lr)]
        if omit:continue
        orders=fills(x).assign(**tag).to_dict('records')
        nav=pd.DataFrame(dict(**tag,date=c.days,nav=x.nav)).to_dict('records')
        for y in range(2020,2027):
            h=c.o.cal[12*(y-2020)];e=c.o.cal[min(82,12*(y-2019))]
            v=x.nav[h:e+1]
            yr.append(dict(**tag,year=y,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
    dp=[]
    for d in details:
        k=d['k'];e=d['end'];idx=[c.names.index(d[j]) for j in ('original_b','b')]
        ok=c.obs[[k,e]][:,idx].all()
        delta=np.nan
        if ok:
            rr=c.q['O'][e,idx]/c.q['O'][k,idx]-1
            delta=rr[1]-rr[0]
        dp.append(dict(**tag,**d,price_ok=ok,passive_spread=delta))
    return ac,mo,yr,orders,nav,dp if not omit else []
def run():
    setup51();snapshots()
    jobs=[(m,r,'') for m in ['S','R'] for r in GROUP if m=='S' or r!='SAME']
    jobs+=[(m,r,t) for m in ['S','R'] for r in ['EU8','PLUS'] for t in GROUP[r]]
    with ProcessPoolExecutor(5) as pool:
        out=list(pool.map(case,jobs))
    for k,n in enumerate(['accounts','monthly','yearly','orders','nav','plans']):
        df=pd.DataFrame(sum([x[k] for x in out],[]))
        if n=='nav':df=df.pivot(index='date',columns=['method','universe'],values='nav');df.columns=['_'.join(v) for v in df];df=df.reset_index()
        data.write(df,'eu_'+n)
    print('ET52',len(jobs),'configurations')
def diag():
    a=data.read('eu_accounts')
    u=a.query("year==2022").set_index(['method','universe','omit','scenario'])
    y=data.read('eu_monthly').query("omit=='-'").pivot(index='month',columns=['method','universe'],values='logret')
    p=data.read('eu_plans')
    r=[];summary=[];labels=[];contr=[];sensitivity=[]
    for m in ['S','R']:
        for g in GROUP:
            if m=='R' and g=='SAME':continue
            val=u.loc[m,g,'-','base'];base=u.loc[m,'BASE','-','base']
            sub=p[(p.method==m)&(p.universe==g)]
            win=sub[sub.changed&sub.price_ok]
            n_affected=0
            if m=='R':
                basep=p[(p.method=='R')&(p.universe=='BASE')]
                n_affected=int((basep[['a','b']].values!=sub[['a','b']].values).any(1).sum())
            log=y[m,g]-y[m,'BASE']
            stress=np.array([u.loc[m,g,'-',sc].cagr-u.loc[m,'BASE','-',sc].cagr for sc in STRESS[1:]])
            sample=a.query('year==2022 and method==@m and universe==@g and omit!="-"')
            for x in sample.itertuples():
                sensitivity.append(dict(method=m,universe=g,omit=x.omit,cagr=x.cagr,mdd=x.mdd,vs_base=x.cagr-base.cagr,vs_full=x.cagr-val.cagr))
            summary.append(dict(method=m,universe=g,cagr=val.cagr,dd=val.mdd,vs_base=val.cagr-base.cagr,vs_E14=val.cagr-u.loc['S','BASE','-','base'].cagr,
              dd_base=val.mdd-base.mdd,nchanged=n_affected if m=='R' else int(sub.changed.sum()),plans_new=int(sub.has_new.sum()),
              passive_n=len(win) if m=='S' else np.nan,passive_win=int((win.passive_spread>0).sum()) if m=='S' else np.nan,passive=win.passive_spread.mean() if m=='S' else np.nan,
              log_all=log.sum(),log_pre=log.iloc[:24].sum(),log_post=log.iloc[24:].sum(),log_trim3=np.sort(log)[:-3].sum(),log_wins=int((log>1.e-12).sum()),stress_min=stress.min(),stress_max=stress.max(),omit_min=sample.cagr.min()-base.cagr,blocked=val.blocked,stale=val.stale,orders=val.orders,vol=val.vol))
        for g,b in [('TECH','BASE'),('STYLE','BASE'),('EU8','BASE'),('PLUS','BASE'),('PLUS','EU8')]:
            diff=y[m,g]-y[m,b]
            labels.append((m,g,b));contr.append(diff.values*12)
    ci=[]
    for block in (3,6,12):
        for (m,g,b),(est,lo,hi) in zip(labels,boot(np.stack(contr,axis=1),block)):
            ci.append(dict(method=m,universe=g,ref=b,block=block,annual_log=est,lo=lo,hi=hi))
    data.write(ci,'eu_bands');data.write(summary,'eu_summary');data.write(sensitivity,'eu_omit')
    print(data.read('eu_summary').round(5).to_string(index=False))
if __name__=='__main__':run();diag()
