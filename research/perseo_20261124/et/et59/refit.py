"""ET61 controlled refits and ET62 frozen coefficient projections."""
from common59 import *
import rank55 as rk
import pairs55 as pa
m6=pa.m6
def input_scores(rule):
    if rule in TESTS:
        rk.W=TMP/rule
        rk.save=lambda df,name:save59(df,'rank_fit_'+rule) if name.startswith('rank_fit') else None
        rk.rank('191')
        s=pd.read_pickle(TMP/rule/'191/scores.pkl')
    else:
        s=pd.read_pickle(OLD/'191/scores.pkl')
        old=pd.read_pickle(OLD/'159/scores.pkl')
        coef=pd.read_csv(O/'rank_fit_159.csv').set_index(['month','method'])
        cols=['D_LIST','ridge_raw','top_raw']
        s[cols]=np.nan
        for mo,g in s.groupby(s.date.dt.strftime('%Y-%m')):
            if (mo,'list') not in coef.index:continue
            X=g[rk.C].values-g.groupby(KEY)[rk.C].transform('mean').values
            for method,dest in zip(['list','ridge','top'],cols):
                b=coef.loc[(mo,method)]
                assert pd.Timestamp(b.max_end)<pd.Timestamp(mo)
                s.loc[g.index,dest]=X@b[rk.C].to_numpy(dtype=float)+.1*(method=='top')
        other=s.market.ne('EU');t=old[old.market.ne('EU')].reset_index(drop=True)
        pd.testing.assert_frame_equal(s.loc[other,rk.K+cols].reset_index(drop=True),t[rk.K+cols],atol=1.e-10,rtol=0.)
        s.loc[other,cols]=t[cols].values
    assert (s.known<s.date).all()
    export(s[rk.K+['known','active','D_LIST','ridge_raw','top_raw','native_end','native_logret']],'rank_'+rule)
    return s
def frozen(q):
    coef=pd.read_csv(O/'pair_fit_159.csv').set_index(['month','objective'])
    z=q.copy();z['pr']=np.nan;z['pd']=np.nan
    for mo,g in z.groupby(z.date.dt.strftime('%Y-%m')):
        if (mo,'y') not in coef.index:continue
        for cols,t,scale,dst in [(m6.RF,'y',.04,'pr'),(m6.DF,'dd',.1,'pd')]:
            b=coef.loc[(mo,t)]
            assert pd.Timestamp(b.max_maturity)<pd.Timestamp(mo)
            z.loc[g.index,dst]=(g[cols].values@b[cols].to_numpy(dtype=float))*scale
    return z
def process(rule):
    if rule=='RANK':
        q=frozen(read55('191'))
    else:
        s=input_scores(rule)
        m6.ROOT=R
        m6.parents=lambda cut:s
        def prices(m,cut):
            a=np.load(OLD/'191/m2_work/corrette'/(m+'.npz'))
            return pd.DataFrame(a['open'],index=pd.DatetimeIndex(a['dates']),columns=a['names']).loc[:cut]
        m6.prices=prices
        raw,opp,cov,cand=m6.build()
        if rule=='CAT':
            q=frozen(raw)
            old=read55('159')
            for m in ['TR','USA']:
                cols=KEY+AB+['active','UNION','pr','pd']
                pd.testing.assert_frame_equal(q.loc[q.market.eq(m),cols].reset_index(drop=True),old.loc[old.market.eq(m),cols].reset_index(drop=True),atol=1.e-10,rtol=0.)
        else:
            q,coef=pa.mfit(raw);save59(coef,'pair_fit_'+rule)
            for cut in (m6.CUT,m6.CUT2):
                prefix=raw[raw.date<=cut].copy()
                prefix.loc[prefix.end>cut,['y','dd']]=np.nan
                z,_=pa.mfit(prefix)
                pd.testing.assert_frame_equal(z[['pr','pd']],q.loc[q.date<=cut,['pr','pd']],atol=1.e-10,rtol=0.)
    assert (q.known<q.date).all()
    p=pa.syn.proposals(q)
    p[p.kind=='DD0'].to_pickle(TMP/(rule+'.prop'))
    export(q[['market','date','known','end','a','b','base_a','base_b','anchor','active','L','R','P','UNION','y','dd','pr','pd']],'pair_'+rule)
    print(rule,'OK',flush=True)
if __name__=='__main__':process(sys.argv[1])
