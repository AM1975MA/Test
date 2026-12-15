"""ET58B, post hoc spillover on original F7 accounts. No E14 here."""
from u55 import *
import warnings
sys.path.insert(0,str(R))
import replay_release as r
def run(m):
    macro=pd.read_csv(R/'macro.csv',parse_dates=['date']).set_index('date')
    plan=pd.read_csv(R/'plans'/f'{m}_F7.csv',parse_dates=['date','known']).set_index('date')
    module,engine=r.market.load_reentry(R/'inputs')
    ref=pd.read_csv(R/'reference'/f'{m}_F7_nav.csv.gz',parse_dates=['date'])
    accounts=[];nav=[];orders=[]
    for n in ('159','175','191'):
        a=pd.read_csv(O/f'plans_{n}.csv',parse_dates=['date']).query('market==@m').set_index('date')
        p=plan.copy()
        pd.testing.assert_index_equal(plan.index,a.index)
        pd.testing.assert_frame_equal(p[['a','b']].fillna(''),a[['old_a','old_b']].fillna('').set_axis(['a','b'],axis=1))
        p[['a','b']]=a[['a','b']]
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning);pack=r.market.prepare(m,r.C,macro.loc[:r.END],end=r.END,plans=p.loc[:r.END])
        assert pack.reserve.target.eq(1).all() and pack.reserve.target_benchmark.eq(0).all()
        tape=r.policy.build_tapes(pack)[0]['CONTROLLO']
        for fee,lag in r.CASES:
            v,j,qa=r.simulate(pack,tape,'CONTROLLO',fee,lag,0,module,engine)
            z=ref[(ref.bps==fee)&(ref.lag==lag)].set_index('date').nav.loc[:r.END]
            assert v.index.equals(z.index)
            diff=abs(v-z).max()
            if n=='159' or m=='EU':assert diff<2.e-6
            tag=dict(market=m,n=n,bps=fee,lag=lag)
            nav.append(v.rename('nav').rename_axis('date').reset_index().assign(**tag))
            orders.append(j.assign(**tag))
            for year in (2020,2022):
                u=v.loc[str(year):]
                accounts.append(dict(**tag,year=year,changed=a.changed.sum(),cagr=(u.iloc[-1]/u.iloc[0])**(365.2425/(u.index[-1]-u.index[0]).days)-1,mdd=(u/u.cummax()-1).min(),error=qa['max_nav_error'],vs_reference=diff))
    save(accounts,'native_'+m)
    for k,data in [('nav',nav),('orders',orders)]:
        pd.concat(data).to_csv(W/('native_'+m+'_'+k+'.csv.gz'),index=False,compression={'method':'gzip','mtime':0},float_format='%.14g')
if __name__=='__main__':run(sys.argv[1])
