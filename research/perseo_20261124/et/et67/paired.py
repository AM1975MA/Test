"""ET67. Isolated counterfactuals from the actual E14 prefix before the first order."""
from tools67 import *
from shared import engine
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
C=engine()
D={}
ARMS={'E14':None,'A75':.25,'PARI':.50,'B75':.75}
def prepare(m):
    c=C.load(m)
    mask,a=periods(m,c)
    z=prior('signals').merge(prior('labels'),on=['mi','month','date','market'],validate='one_to_one').query('market==@m').sort_values('mi')
    assert len(z)==82 and z.complete.all() and (z.known<z.date).all() and (z.cutoff<z.date).all()
    assert np.array_equal(c.names[c.ids[c.bound[:-1]]],z[['fav','other']].values)
    np.testing.assert_allclose(z.preference,c.v[c.bound[:-1]],rtol=0,atol=1.e-13)
    cal=old_book(m).query('rule=="E14"')
    assert list(cal.date)==list(c.days.strftime('%Y-%m-%d'))
    np.testing.assert_allclose(c.unit.nav,cal.base,rtol=0,atol=2e-6)
    with np.load(C.P/f'et20/dati/{m}.npz') as raw:
        ix=pd.DatetimeIndex(raw['dates']).get_indexer(c.days)
        assert np.all(np.diff(ix)==1) and ix.min()>=0
        names=pd.Index(raw['names']);op=raw['open'][ix]
    histories={k:C.target(c,np.full(82,w)) for k,w in ARMS.items() if w is not None}
    return c,list(a.itertuples()),list(z.itertuples()),op,names,histories
def episode(job):
    m,i=job
    c,a,z,op,names,stories=D[m]
    v=a[i];s=z[i];st,en,b=v.start,v.stop,v.end_index
    assert s.mi==v.mi==i and s.end==str(c.days[b].date())
    initial=c.unit.nav[st]
    assert initial>0
    j=names.get_indexer([s.fav,s.other]);assert min(j)>=0
    def gross(stop):
        q=op[np.ix_([st,stop],j)]
        if not np.isfinite(q).all() or q.min()<=0:return np.nan
        r=q[1]/q[0]-1
        return 100*(r[1]-r[0])
    full=gross(b);short=gross(en)
    np.testing.assert_allclose(full,-s.gap,atol=1e-10,equal_nan=True)
    tag=dict(market=m,mi=i,month=s.month,date=s.date,event=c.days[en],end=c.days[b],reset=bool(en<b),days=en-st,full_days=b-st)
    labels=dict(**tag,preference=s.preference,MESE=(s.preference-.25)*full,ORIZZONTE=(s.preference-.25)*short,
                gross_BA_event=short,gross_BA_month=full)
    outcomes=[];logs=[];checks=[]
    h=C.trim(c,b)
    for arm,w in ARMS.items():
        if w is None:x=c.unit
        else:
            t=c.original[:b+1].copy()
            t[st:en]=stories[arm][st:en]
            assert np.array_equal(t[en:],c.original[en:b+1])
            x=C.simulate(h,t,h.dist)
        ne=np.max(abs(x.nav[:st+1]-c.unit.nav[:st+1]))
        assert ne<2e-6 and x.err<2e-6
        take=x.i<st;base=c.unit.i<st
        assert np.array_equal(x.i[take],c.unit.i[base]) and np.array_equal(x.j[take],c.unit.j[base])
        for k in ('v','fee','px'):
            np.testing.assert_allclose(getattr(x,k)[take],getattr(c.unit,k)[base],rtol=0,atol=1e-7)
        assert [p['kind'] for p in x.tr[:int(take.sum())]]==[p['kind'] for p in c.unit.tr[:int(base.sum())]]
        active=(x.i>=st)&(x.i<en);all_orders=(x.i>=st)&(x.i<b)
        benefit=(x.nav[en]-c.unit.nav[en])*100/initial
        after=(x.nav[b]-c.unit.nav[b])*100/initial
        labels[arm]=benefit
        if arm=='B75':labels.update(NETTO=benefit,PIANO=after)
        out=dict(**tag,arm=arm,start_nav=initial,event_nav=x.nav[en],end_nav=x.nav[b],prefix_error=ne,
                 ledger_error=x.err,prefix_orders=take.sum(),orders=active.sum(),fees=x.fee[active].sum(),
                 all_orders=all_orders.sum(),total_fees=x.fee[all_orders].sum(),effect=benefit,after=after,
                 drawdown=(x.nav[st:en+1]/np.maximum.accumulate(x.nav[st:en+1])-1).min())
        outcomes.append(out)
        ids=np.where(all_orders)[0]
        for k in ids:
            logs.append(dict(market=m,mi=i,arm=arm,date=x.days[x.i[k]],pre_event=bool(x.i[k]<en),
                            kind=x.tr[k]['kind'],ticker=c.names[x.j[k]],notional=x.v[k],fee=x.fee[k]))
        # Additional truncated run at the event checks independence from the suffix.
        if en<b and w is not None:
            e=C.trim(c,en)
            cut=C.simulate(e,t[:en+1],e.dist)
            val=max(abs(cut.nav-x.nav[:en+1]))
            assert val<2e-6 and np.array_equal(cut.i,x.i[x.i<en])
            checks.append(dict(market=m,mi=i,arm=arm,max_error=val))
    assert labels['E14']==0 and (en<b or labels['NETTO']==labels['PIANO'])
    labels.update(common=np.isfinite([labels[q] for q in MODELS]).all(),win=score(labels['NETTO']))
    return labels,outcomes,logs,checks
if __name__=='__main__':
    for m in M:D[m]=prepare(m)
    jobs=[(m,i) for i in range(82) for m in M]
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        out=list(pool.map(episode,jobs,chunksize=2))
    labels,paths,logs,checks=zip(*out)
    save(labels,'labels');save(sum(paths,[]),'episodes');save(sum(checks,[]),'cut_checks')
    pack(pd.DataFrame([x for entries in logs for x in entries]),'paired_orders')
    x=get('labels')
    assert len(x)==246 and x.NETTO.notna().all()
    print('Non-matching gross input windows',x.loc[~x.common,['market','month']].values)
    print('ET67 paths',len(get('episodes')),'truncations',len(get('cut_checks')))
