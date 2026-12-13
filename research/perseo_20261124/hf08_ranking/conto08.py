"""One vote per month. Common-state ranking utility and autonomous economic comparisons."""
from verifica import *
import portafoglio as t3
from publish import manifest
KEY=engine.KEY
COMPARE=[('Insieme',a) for a in MAIN if a!='Insieme']
def utilities(ver,data):
    s=pd.read_pickle('tmp/actions.pkl')
    y=pd.read_pickle('tmp/y_'+ver+'.pkl')
    ref=read('scelte_comuni')
    labels=y.set_index(H).y
    def returns(col):return labels.reindex(pd.MultiIndex.from_frame(s[K+[col]])).to_numpy()
    s['pay']=np.where(s.action.ne(0),s.weight*(returns('challenger')-returns('old'))-s.cost,0.)
    s=s.merge(y[K+['full']].drop_duplicates(),on=K,validate='m:1')
    s['pay']=s.pay.where(s.full&s.cost_ok)
    assert s.pay.notna().equals(s.full&s.cost_ok)
    s['best']=s.pay.where(~s.veto).groupby([s.market,s.date]).transform('max')
    s['pre_best']=s.groupby(K).pay.transform('max')
    a=ref.merge(s[ID+['pay','full','best','pre_best']],left_on=K+['choice'],right_on=ID,validate='m:1')
    a['regret']=a.best-a.pay
    assert a.regret.min()>=-EPS
    a['common']=common(a,'full')
    a=a.merge(s[ID+['pay']].rename(columns={'action':'pre','pay':'before_veto'}),on=K+['pre'],validate='m:1')
    a['pre_regret']=a.pre_best-a.before_veto
    details=data['decisioni'].loc[lambda t:t.scenario.eq('base'),K+['arm','common_action','common_proposal','action','proposal','cost','net','scheduled','buy_on_day','orders_on_day','diverged']]
    assert len(details)==len(a)==174*len(ARMS)
    del a['action']
    a=a.rename(columns={'cost':'shared_cost'})
    a=a.merge(details,on=K+['arm'],validate='1:1')
    assert a.choice.eq(a.common_action).all() and a.pre.eq(a.common_proposal).all()
    choices=s[ID+['position','old_position','gap','agree','missing64','weight','pay']].rename(columns={'position':'to_rank','old_position':'from_rank','weight':'path_weight','pay':'fixed_state_for_path_choice'})
    a=a.merge(choices,on=ID,validate='m:1')
    assert a.loc[a.action.gt(0),'to_rank'].between(1,10).all()
    for arm,sub in a[a.action.gt(0)].groupby('arm'):
        assert sub.merge(s[ID+[arm]],on=ID)[arm].gt(0).all()
    save(ver+'_decisioni_comuni',a,True)
    rows=[];series={}
    for m,h in a.groupby('market'):
        mat=h.pivot(index='date',columns='arm',values='pay')
        mat.index=mat.index.strftime('%Y-%m')
        mat['UNICA']=mat.Insieme*0
        for arm,b in [(k,'UNICA') for k in MAIN]+COMPARE:
            series[m,arm,b]=mat[arm]-mat[b]
        for arm,d in h.groupby('arm'):
            for tag,mask in [('own',d.full),('common',d.common),('since23',d.common&(d.date.dt.year>=2023))]:
                z=d[mask]
                p=z[z.choice.gt(0)]
                rows.append(dict(market=m,arm=arm,version=ver,sample=tag,n=len(z),eligible=d.available.gt(0).sum(),
                       proposed=d.pre.ne(0).sum(),changes=d.choice.ne(0).sum(),valid_changes=len(p),
                       success=p.pay.gt(0).sum(),mean=z.pay.mean(),conditional=p.pay.mean(),worst=z.pay.min(),
                       regret=z.regret.mean(),pre_regret=z.pre_regret.mean(),best=z.best.mean(),
                       actual=d.action.gt(0).sum(),buys=d.buy_on_day.sum(),diverged=d.diverged.sum()))
    return pd.DataFrame(rows),family(series,['market','arm','ref'],ver)

def economic(data):
    q=pd.read_csv('results/D2_metriche.csv',float_precision='round_trip').set_index(KEY+['period'])
    rec=pd.read_csv('results/D2_riconciliazione.csv')
    raw=data['metriche']
    months=data['mesi']
    om=data['omissioni']
    pref=data['prefissi']
    full=pd.concat([data['riconciliazione'],rec])
    assert len(rec)==108 and len(full)==216
    assert full[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7
    assert full.max_positions.max()<=2 and full.min_cash.min()>-1.e-7
    assert pref.err.max()<1.e-7 and len(pref)==147 and om.error.max()<1.e-7
    np.testing.assert_allclose(months.groupby(KEY).log.sum().sort_index(),raw[raw.period.eq('main')].set_index(KEY).log.sort_index(),atol=1.e-11,rtol=0.)
    base=months[months.scenario.eq('base')].pivot(index='month',columns=['market','arm'],values='log')
    assert np.isfinite(base).all().all() and base.shape==(58,27)
    assert base.index.tolist()==list(GRID)
    main=raw.set_index(KEY+['period'])
    vol=data['nav'].query("date >= '2022-01-01'").groupby(KEY).nav.agg(lambda x:x.pct_change().std()*np.sqrt(252))
    refs=[(a,b) for a in MAIN for b in ['UNICA','F7']]+COMPARE
    pairs=refs+[(a,'UNICA') for a in ['Stretta','Accordo']]
    rows=[]; series={}
    for m in M:
        for a,b in pairs:
            y=base[m,a]-base[m,b]
            y=y.mask(abs(y)<EPS,0.)
            if (a,b) in refs:series[m,a,b]=12*y
            def gap(field='cagr',sc='base',period='main',target=main):
                r=target.at[(m,a,sc,period),field]-target.at[(m,b,sc,period),field]
                return float(r) if abs(r)>EPS else 0.
            account=main.loc[(m,a,'base','main')]
            sub=om.query("level=='decisione' and market==@m and arm==@a")
            assert account.changes==len(sub)
            vals=sub.without+gap()-gap_from_unica(main,m,a)
            rows.append(dict(market=m,arm=a,ref=b,changes=int(account.changes),cagr=account.cagr,maxdd=account.maxdd,
                delta=gap(),delta_dd=gap('maxdd'),delta_orders=gap('orders'),delta_fees=gap('fees'),
                delta_vol=vol[m,a,'base']-vol[m,b,'base'],delta_turnover=gap('annual_turnover'),delta_stops=gap('stops'),
                delta_cost=gap(sc='cost'),delta_lag=gap(sc='lag'),delta_joint=gap(sc='joint'),delta_2023=gap(period='since_2023'),
                D2=gap(target=q),D2_joint=gap(sc='joint',target=q),delta_full=gap(period='full'),residuo_log=t3.residuo(y),
                log_total=y.sum(),log_no_best=y.sum()-y.max(),top3='|'.join(y.nlargest(3).index),
                min_without=vals.min() if len(vals) else gap(),max_without=vals.max() if len(vals) else gap(),
                critical_date=sub.loc[vals.idxmin(),'date'] if len(vals) else ''))
    bands=family(series,['market','arm','ref'],'base')
    p=bands.query('block==6 and start=="2022-01"')
    assert len(p)==42
    z=pd.DataFrame(rows).merge(p,on=['market','arm','ref'],how='left',validate='1:1')
    t3.ARMI=dict.fromkeys(MAIN,'R01')
    gates=t3.schermo(raw,p[p.ref.isin(['F7','UNICA'])],z,om)
    gates['incremental']=[a!='Insieme' or z.loc[(z.market==m)&(z.arm==a)&z.ref.isin(MAIN),'delta'].gt(0).all() for m,a in gates[['market','arm']].values]
    gates['ok_all']=gates.eval('ok_economico & incremental').groupby(gates.arm).transform('all')
    save('criteri',gates)
    save('confronti',z)
    save('conto_bande',bands)
    save('volatilita',vol.rename('vol').reset_index())
    for name in ['metriche','mesi','prefissi','riconciliazione','omissioni']:
        frame=data[name].copy()
        if 'family' in frame:frame['family']=frame.groupby(['market','family'],sort=True).ngroup()
        save(name,frame,name in ['mesi','omissioni'])
    year=months.assign(year=months.month.str[:4]).groupby(KEY+['year']).log.agg(['sum','size']).reset_index()
    save('anni',year.assign(growth=np.expm1(year['sum'])))
    engine.export(data)
    print(z.query('ref=="UNICA"').pivot(index='arm',columns='market',values='delta').mul(100).round(3))
def gap_from_unica(main,m,a):
    return main.at[(m,a,'base','main'),'cagr']-main.at[(m,'UNICA','base','main'),'cagr']
if __name__=='__main__':
    data=pd.read_pickle('tmp/data.pkl')
    u,b=zip(*(utilities(v,data) for v in ['base','D2','terminale']))
    save('utilita',pd.concat(u,ignore_index=True))
    save('utilita_bande',pd.concat(b,ignore_index=True))
    economic(data)
    manifest()
