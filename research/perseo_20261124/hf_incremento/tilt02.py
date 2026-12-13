"""HF02B. Adjust the relative split only. All other accounting code belongs to C01."""
from scoring import *
from concurrent.futures import ProcessPoolExecutor
import conto as c
from evaluate import get
NEW=['Rich','RichToto']

def replay(m):
    ctrl=c.controls(m)
    h=c.History(ctrl,pd.DataFrame(),trail=False)
    pk,base=ctrl[0]['UNICA']
    v=pd.read_csv('results/B_pesi.csv',parse_dates=['date'],float_precision='round_trip').query('market==@m').set_index('date')
    assert set(v.index)==h.opportunities
    # Until a new plan arrives, the current plan remains active. No end date is used in forecasting.
    tape=pk.plans.index.to_series().reindex(pk.days,method='ffill')
    n=len(pk.days)
    ia,ib=pk.q['d1'][0],pk.q['d2'][0]
    ii=np.arange(n)
    mass=base[ii,ia]+base[ii,ib]
    pair=(ia!=ib)&(base[ii,ia]>1e-10)&(base[ii,ib]>1e-10)
    dates=pk.days.get_indexer(v.index)
    assert np.all(dates>=0)
    np.testing.assert_allclose(v.native,h.wa[dates],atol=1.e-12,rtol=0.)
    keep=tape.isin(v.index).values&pair
    w=tape.map(v.native).to_numpy()
    np.testing.assert_allclose(base[ii[keep],ia[keep]],w[keep]*mass[keep],atol=1e-12,rtol=0.)
    results=[]
    for arm in NEW:
        target=base.copy()
        wa=tape.map(v[arm]).to_numpy()
        target[ii[keep],ia[keep]]=(mass*wa)[keep]
        target[ii[keep],ib[keep]]=(mass*(1-wa))[keep]
        assert abs(wa[keep]-w[keep]).max()<=.05+1.e-12
        assert np.allclose(target.sum(1),base.sum(1),atol=1e-12,rtol=0.)
        assert np.array_equal(target[:,-2:],base[:,-2:]) and np.all(target>=0)
        assert np.array_equal(target>0,base>0)
        for sc in c.CASES:
            out=c.run_native(pk,target,sc)
            ledger=c.ledger(m,arm,sc,out,h)
            assert ledger['riconciliazione'].max_nav.max()<1e-7
            earlier=pd.read_pickle('tmp/base_'+m+'_nav.pkl').query('arm=="UNICA" and scenario==@sc').set_index('date')
            dist=abs(earlier.nav-out['nav'])
            assert dist.loc[:v.index.min()].max()<1.e-7
            proposals=((v[arm]-v.native).abs()>1.e-12).to_numpy()
            eligible=proposals&keep[dates]
            for i,period in ledger['metriche'].period.items():
                in_window=v.index.year>=(2023 if period=='since_2023' else 2022)
                ledger['metriche'].loc[i,'n_proposals']=int((in_window&proposals).sum())
                ledger['metriche'].loc[i,'n_two_leg_targets']=int((in_window&eligible).sum())
            ledger['metriche'].drop(columns=['changes','diverged'],inplace=True)
            ledger['mesi'].drop(columns=['intervention','decision'],inplace=True)
            ledger['mesi']['proposal']=ledger['mesi'].month.isin(v.index[proposals].strftime('%Y-%m'))
            ledger['mesi']['two_leg_target']=ledger['mesi'].month.isin(v.index[eligible].strftime('%Y-%m'))
            results.append(ledger)
    audit=v.assign(two_leg_target=keep[dates],target_a=base[dates,ia[dates]],target_b=base[dates,ib[dates]])
    audit.reset_index().to_csv(f'tmp/target_{m}.csv',index=False)
    print(m,int(keep[dates].sum()),'eligible starts',flush=True)
    return {k:pd.concat([x[k] for x in results],ignore_index=True) for k in results[0]}

def main():
    with ProcessPoolExecutor(3) as pool:
        out=list(pool.map(replay,M))
    save(pd.concat([pd.read_csv(f'tmp/target_{m}.csv',float_precision='round_trip') for m in M]),'B_ammissibilita',False)
    dfs={k:pd.concat([d[k] for d in out],ignore_index=True) for k in out[0]}
    for k in ('mesi','riconciliazione','metriche'):
        save(dfs[k],'B_'+k,False)
    nav=dfs['nav']
    fills=c.check_sessions(dfs['eseguiti'])
    assert not (fills.date_unknown|fills.off_session).any()
    pos=dfs['posizioni']
    codes={t:i for i,t in enumerate(sorted(set(fills.ticker)|set(pos.ticker)|set(nav.a)|set(nav.b)))}
    for tab,cols in [(nav,['a','b']),(fills,['ticker']),(pos,['ticker'])]:
        for col in cols:tab[col]=tab[col].map(codes)
    base=['market','arm','scenario','date']
    for k,d,cols in [('nav',nav,['nav','cash_after','a','b','A','B','stops','exposure_after']),
                     ('eseguiti',fills,['ticker','kind','notional','fee','volume_flag','low_absent','low_above_open']),
                     ('posizioni',pos,['ticker','observed'])]:
        compact(d[base+cols].round(6),'B_'+k)
    metr=pd.concat([dfs['metriche'],get('metriche',[])])
    q=metr.set_index(['market','arm','scenario','period'])
    months=pd.concat([dfs['mesi'],get('mesi',[])])
    curve=months.query('scenario=="base"').pivot(index='month',columns=['market','arm'],values='log')
    assert len(curve)==58
    stats2=[]; diff={}
    for m in M:
        for a in NEW:
            for ref in ['UNICA','F7']+(['Rich'] if a=='RichToto' else []):
                def gap(field='cagr',sc='base',p='main'):
                    return q.loc[(m,a,sc,p),field]-q.loc[(m,ref,sc,p),field]
                y=(curve[m,a]-curve[m,ref])
                diff[m,a,ref]=12*y
                stats2.append(dict(market=m,arm=a,ref=ref,cagr=q.loc[(m,a,'base','main'),'cagr'],
                    dd=q.loc[(m,a,'base','main'),'maxdd'],delta=gap(),delta_dd=gap('maxdd'),
                    min_stress=min(gap(sc=sc) for sc in ('cost','lag','joint')),
                    min_dd=min(gap('maxdd',sc) for sc in c.CASES),joint=gap(sc='joint'),
                    since2023=gap(p='since_2023'),log_ex3=y.sort_values().iloc[:-3].sum(),
                    turnover=gap('annual_turnover'),fees=gap('fees'),orders=gap('orders')))
    matrix=pd.DataFrame(diff)
    matrix.columns.names=['market','arm','ref']
    bands=pd.concat([common_bands(matrix,b).reset_index() for b in stats.BLOCCHI])
    save(bands,'B_bande_pesi',False)
    compare=pd.DataFrame(stats2)
    save(compare,'B_confronti_pesi',False)
    print(compare[compare.arm=='RichToto'].round(6).to_string(index=False))
if __name__=='__main__':main()
