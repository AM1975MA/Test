"""HF09 • same C01 accounting as HF08 with independent growth and momentum controls."""
from piani09 import *

def parity(data):
    keys=KEY+['period']
    for name in ['metriche','D2_metriche','B_metriche']:
        ref=pd.read_csv(ROOT/'results'/(name+'.csv'),float_precision='round_trip')
        current=pd.read_csv('results/D2_metriche.csv',float_precision='round_trip') if name.startswith('D2') else data['metriche']
        ref=ref[ref.arm.isin(['Insieme','UNICA','F7','Avviso'])]
        match=current.merge(ref,on=keys,validate='1:1')
        assert len(match)==len(ref)
        for k in ['cagr','maxdd','final','fees','orders','changes']:
            assert abs(match[k+'_x']-match[k+'_y']).max()<1.e-7

def economic(data):
    q=pd.read_csv('results/D2_metriche.csv',float_precision='round_trip').set_index(KEY+['period'])
    rec=pd.read_csv('results/D2_riconciliazione.csv')
    raw=data['metriche']
    months=data['mesi']
    om=data['omissioni']
    pref=data['prefissi']
    full=pd.concat([data['riconciliazione'],rec])
    assert len(rec)==120 and len(full)==240
    assert full[['max_nav','max_quantity','max_native','max_cash']].max().max()<1.e-7
    assert full.max_positions.max()<=2 and full.min_cash.min()>-1.e-7
    assert pref.err.max()<1.e-7 and len(pref)==168 and om.error.max()<1.e-7
    np.testing.assert_allclose(months.groupby(KEY).log.sum().sort_index(),raw[raw.period.eq('main')].set_index(KEY).log.sort_index(),atol=1.e-11,rtol=0.)
    base=months[months.scenario.eq('base')].pivot(index='month',columns=['market','arm'],values='log')
    assert np.isfinite(base).all().all() and base.shape==(58,30)
    assert base.index.tolist()==list(GRID)
    main=raw.set_index(KEY+['period'])
    vol=data['nav'].query("date >= '2022-01-01'").groupby(KEY).nav.agg(lambda x:x.pct_change().std()*np.sqrt(252))
    refs=[(a,b) for a in MAIN for b in ['UNICA','F7']]+COMPARE
    pairs=refs+[(a,'UNICA') for a in OTHER]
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
    assert len(p)==36
    z=pd.DataFrame(rows).merge(p,on=['market','arm','ref'],how='left',validate='1:1')
    t3.ARMI=dict.fromkeys(MAIN,'R01')
    gates=t3.schermo(raw,p[p.ref.isin(['F7','UNICA'])],z,om)
    gates['incremental']=[a!='Integrata' or z.loc[(z.market==m)&(z.arm==a)&z.ref.isin(MAIN),'delta'].gt(0).all() for m,a in gates[['market','arm']].values]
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
    parity(data)
    prev.MAIN=MAIN
    prev.COMPARE=COMPARE
    prev.ARMS=ARMS
    u,b=zip(*(utilities(v,data) for v in ['base','D2']))
    save('utilita',pd.concat(u,ignore_index=True))
    save('utilita_bande',pd.concat(b,ignore_index=True))
    economic(data)
    manifest()
