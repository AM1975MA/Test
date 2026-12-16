"""ET62B. Exact 2^3 coalition cube on the calibration archive only."""
from common59 import *
import itertools
def arm(key,i):return key+str(i)
ref={'F0':'PAIR','F7':'F191','D0':'D191_A1H1','D7':'D191'}
def generate():
    from decisions import valid,adjust
    parts=[];masks=[]
    for key in ('F','D'):
        p=props55(key+'191' if key=='D' else '191').loc[:,:'n_pool']
        first=valid('191').to_frame(index=False).groupby('market').date.min()
        before=props55('159').loc[:,:'n_pool'] if key=='F' else p[p.date>=p.market.map(first)]
        for i in range(8):
            use=[m for j,m in enumerate(M) if i&(1<<j)]
            h=pd.concat([before[~before.market.isin(use)],p[p.market.isin(use)]],ignore_index=True)
            assert not h.duplicated(KEY).any()
            g=adjust(p,h,'MIX');assert (g.last_maturity.isna()|g.last_maturity.lt(g.date.dt.to_period('M').dt.start_time)).all()
            parts.append(g.assign(rule=arm(key,i)))
            masks.append(dict(rule=arm(key,i),experiment=key,mask=i,**{m:int(m in use) for m in M}))
    data=pd.concat(parts,ignore_index=True)
    save59(masks,'masks');export(data,'source_proposals')
    data.to_pickle(TMP/'source.pkl')
def decide(m):
    from decisions import decisions
    d=decisions(m,pd.read_pickle(TMP/'source.pkl'))
    z=pd.read_csv(OUT/f'plans_{m}.csv',parse_dates=['date','known'])
    for a,b in ref.items():
        cols=['date','known','accepted','calibrated','score','prob','a','b','suggested_a','suggested_b']
        pd.testing.assert_frame_equal(d.loc[d.rule==a,cols].reset_index(drop=True),z.loc[z.rule==b,cols].reset_index(drop=True),check_dtype=False,atol=1.e-10,rtol=0.)
    save59(d,'source_plans_'+m)
def run(m):
    import accounts
    d=pd.read_csv(OUT/f'source_plans_{m}.csv',parse_dates=['date','known'])
    accounts.run(m,d)
def shap(x):
    assert set(x)==set(range(8))
    a=np.zeros(3)
    for perm in itertools.permutations(range(3)):
        before=0
        for j in perm:
            after=before|(1<<j)
            a[j]+=(x[after]-x[before])/6
            before=after
    delta=x[7]-x[0];assert abs(sum(a)-delta)<1.e-11
    return dict(base=x[0],final=x[7],delta=delta,**{'from_'+m:v for m,v in zip(M,a)},**{'mask_'+str(i):x[i] for i in range(8)})
def results():
    gains=[];events=[];checks=[]
    for m in M:
        d=pd.read_csv(OUT/f'source_plans_{m}.csv',parse_dates=['date']).query('date>=@FIRST and date<@END')
        src=pd.read_csv(OUT/f'source_accounts_{m}.csv')
        pri=pd.read_csv(OUT/f'accounts_{m}.csv')
        for kind in ['F','D']:
            z=d[d.rule.str.startswith(kind)]
            for dt,g in z.groupby('date'):
                assert len(g)==8
                if g.accepted.nunique()==1:continue
                rec=shap({int(t.rule[1]):int(t.accepted) for t in g.itertuples()})
                events.append(dict(market=m,experiment=kind,date=dt,guards=g.changed.sum(),accepted=g.accepted.sum(),**rec))
        q=src[src.year.eq(2022)]
        for (fee,lag),g in q.groupby(['bps','lag']):
            for kind in ['F','D']:
                rec=shap({int(t.rule[1]):t.cagr for t in g[g.rule.str.startswith(kind)].itertuples()})
                gains.append(dict(market=m,experiment=kind,bps=fee,lag=lag,**rec))
        u=pd.read_csv(TMP/f'source_{m}_nav.csv.gz').set_index(['account','date','bps','lag']).nav
        v=pd.read_csv(TMP/f'{m}_nav.csv.gz').set_index(['account','date','bps','lag']).nav
        for a,b in ref.items():
            va=u.loc[src.loc[src.rule==a,'account'].iloc[0]].sort_index()
            vb=v.loc[pri.loc[pri.rule==b,'account'].iloc[0]].sort_index()
            assert va.index.equals(vb.index)
            err=abs(va-vb).max();assert err<2.e-6
            checks.append(dict(market=m,source=a,ref=b,days_cases=len(va),error=err))
    save59(gains,'shapley_cagr');save59(events,'shapley_proposals');save59(checks,'source_parity')
if __name__=='__main__':
    if sys.argv[1]=='generate':generate()
    elif sys.argv[1]=='results':results()
    elif sys.argv[1]=='decide':decide(sys.argv[2])
    else:run(sys.argv[2])
