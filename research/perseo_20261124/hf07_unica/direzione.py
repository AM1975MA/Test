"""Exploratory HF07B: attribute the two directions of the frozen combined weight adjustment."""
from simula import *
from hashlib import sha256
def split(m):
    p=plans(m)
    move=(p.Insieme-.5).abs()-(p.UNICA-.5).abs()
    p['Riduci']=p.Insieme.where(move<-EPS,p.UNICA)
    p['Rafforza']=p.Insieme.where(move>EPS,p.UNICA)
    arms=['Riduci','Rafforza']
    ctrl=c.controls(m)
    hist=c.History(ctrl,pd.DataFrame(),trail=False)
    pk,u=ctrl[0]['UNICA']
    tapes={a:adjust(pk,u,p,a) for a in arms}
    np.testing.assert_allclose(tapes['Riduci']+tapes['Rafforza']-u,adjust(pk,u,p,'Insieme'),atol=EPS,rtol=0.)
    tables=defaultdict(list)
    for a,t in tapes.items():
        for sc in c.CASES:
            result=c.run_native(pk,t,sc)
            ledger=c.ledger(m,a,sc,result,hist)
            for k,frame in ledger.items():tables[k].append(frame)
    data={k:pd.concat(parts,ignore_index=True) for k,parts in tables.items()}
    daily=data.pop('nav')
    t=c.check_sessions(data.pop('eseguiti'))
    assert not (t.date_unknown|t.off_session).any()
    ids={v:j for j,v in enumerate(pk.q['tickers'])}
    t['ticker']=t.ticker.map(ids)
    assert t.ticker.notna().all()
    save(t[KEY+['date','ticker','kind','fee','notional']].round(6),'B_eseguiti_'+m,True)
    save(daily[KEY+['date','nav','cash_after','A','B','multiplier','rebalance','exposure_after','blocked']].round(6),'B_nav_'+m,True)
    data.pop('posizioni')
    data['piani']=p[['market','date','UNICA','Insieme']+arms]
    data['metriche']=data['metriche'].drop(columns=['changes','diverged'])
    data['mesi']=data['mesi'].drop(columns=['intervention','decision'])
    return data

if __name__=='__main__':
    assert sha256((OUT/'piani.csv').read_bytes()).hexdigest()=='91439c09bbb4dc5f953ac87941850e8022cc9a6700202b3e7429d7112d4f1a68'
    with ProcessPoolExecutor(3) as pool:out=list(pool.map(split,M))
    for k in out[0]:save(pd.concat([a[k] for a in out],ignore_index=True),'B_'+k,k=='mesi')
    def metrics(pre):
        return pd.read_csv(OUT/(pre+'metriche.csv'),float_precision='round_trip').query('period=="main"').set_index(KEY)
    data=pd.concat([metrics(''),metrics('B_')])
    rec=[]
    for m in M:
        for sc in c.CASES:
            def at(a):return data.loc[(m,a,sc)]
            ref=at('UNICA')
            def dx(a):return at(a).log-ref.log
            resid=dx('Insieme')-dx('Riduci')-dx('Rafforza')
            for arm in ['Riduci','Rafforza','Insieme']:
                v=at(arm)
                rec.append(dict(market=m,scenario=sc,arm=arm,cagr=v.cagr,maxdd=v.maxdd,delta=v.cagr-ref.cagr,
                                dd=v.maxdd-ref.maxdd,fees=v.fees-ref.fees,orders=v.orders-ref.orders,
                                total_log=dx(arm),interaction_log=resid,trough=v.maxdd_date))
    save(pd.DataFrame(rec),'B_contributi')
    print(pd.DataFrame(rec).query('scenario=="base"').to_string(index=False))
