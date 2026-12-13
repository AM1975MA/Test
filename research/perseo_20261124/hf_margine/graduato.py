"""Exploratory HF04B. Continuous response to the frozen probabilities, no threshold fitting."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
from conto04 import M,h,c,KEY,B,CASES,t3,common_bands,np,pd
from margine import K,START
from evaluate import save
ARMS=['hist','vol','mix']
TESTS=[(a,b) for a in ARMS for b in ['UNICA','F7']]+[('vol','hist'),('mix','hist'),('mix','vol')]

def adjusted(r,p):
    # Hold the decision until the next actual plan, including native protection changes.
    assert (p.between(0,1)).all()
    scale=r.plan.map(p.where(r.valid.reindex(p.index),0.)).fillna(0.).to_numpy()
    idx=r.i[(scale>0)&r.pair]
    t=r.base.copy()
    for col in [r.ia,r.ib]:
        a=col[idx]
        t[idx,a]+=scale[idx]*(r.mass[idx]/2-r.base[idx,a])
    assert np.max(abs(t.sum(1)-r.base.sum(1)))<1.e-12
    assert np.array_equal(t>0,r.base>0) and np.array_equal(t[:,-2:],r.base[:,-2:])
    return t

def worker(m):
    s=pd.read_csv('results/segnali.csv',parse_dates=['date'])
    r=h.Run(m,s)
    d=pd.read_csv('results/previsioni.csv',float_precision='round_trip',parse_dates=['date'])
    d=d.loc[d.market.eq(m)].set_index('date')
    valid=r.valid.reindex(d.index)
    position=r.days.get_indexer(d.index)
    native=np.maximum(r.base[position,r.ia[position]],r.base[position,r.ib[position]])/r.mass[position]
    assert len(d)==52 and valid.sum()==51
    np.testing.assert_allclose(d.weight_h[valid],native[valid],rtol=0.,atol=1.e-12)
    logs=[];checks=[];w=d[['market','weight_h','p_hist','p_vol','p_mix']].copy()
    cuts=sorted(set([pd.Timestamp('2024-06-14'),pd.Timestamp('2025-06-30'),START]+
               list(r.v.groupby(r.v.index.year).head(1).index)))
    w['eligible']=valid
    w['native']=native
    for a in ARMS:
        p=d['p_'+a]
        t=adjusted(r,p)
        w[a]=np.maximum(t[position,r.ia[position]],t[position,r.ib[position]])/r.mass[position]
        np.testing.assert_allclose(w[a],np.where(valid,.5+(1-p)*(w.weight_h-.5),native),atol=1.e-12,rtol=0.)
        for sc in CASES:
            res=c.run_native(r.pk,t,sc)
            curve=res['nav']
            prior=r.native[r.native.scenario.eq(sc)].set_index('date').nav
            assert np.max(abs((curve-prior).loc[:d.index[0]]))<1.e-7
            logs.append(c.ledger(m,a,sc,res,r.h))
            if sc=='base':
                # Perturb all later probabilities, including those whose initial value was zero.
                for cut in cuts:
                    moved=adjusted(r,p.where(p.index<=cut,1-p))
                    assert np.array_equal(moved[r.days<=cut],t[r.days<=cut])
                    trial=c.run_native(r.pk,moved,sc)
                    err=abs(curve-trial['nav']).loc[:cut].max()
                    assert err<1.e-7
                    checks.append(dict(market=m,arm=a,cut=cut,error=err))
    data={}
    for k in logs[0]:
        prior=pd.read_pickle(f'tmp/base_{m}_{k}.pkl')
        data[k]=pd.concat([prior]+[s[k] for s in logs],ignore_index=True)
    data['checks']=pd.DataFrame(checks)
    data['weights']=w.reset_index()
    return data

def evaluate(data):
    nav=data['nav'];fills=c.check_sessions(data['eseguiti'])
    assert not (fills.date_unknown|fills.off_session).any()
    pos=data['posizioni'].copy()
    rec=data['riconciliazione'].drop(columns=['trail_changes','first_decision','first_path_difference'])
    assert len(rec)==60 and rec.max_positions.max()<=2 and rec.min_cash.min()>-1.e-7
    assert rec[['max_nav','max_quantity','max_cash','max_native']].max().max()<1.e-7
    save(rec,'B_riconciliazione',False)
    save(data['checks'],'B_prefissi',False)
    print('Paths',len(rec),'orders',len(fills),'NAV rows',len(nav),'max error',rec.max_nav.max(),flush=True)
    gross=data['weights']
    gross['change']=gross.mix-gross.vol
    save(gross,'B_pesi',False)
    s=pd.read_csv('results/esiti.csv.gz',float_precision='round_trip',parse_dates=['date']).query('support=="base" and common')
    g=gross.merge(s[K+['d','tilt']],on=K,validate='1:1')
    assert len(g)==135
    g['effect']=g.change*g.d
    g['vs_unica']=(g.mix-g.native)*g.d
    np.testing.assert_allclose(g.vs_unica,np.where(g.eligible,-g.p_mix*g.tilt,0.),atol=1.e-12)
    save(g,'B_effetti',False)
    summary=[]
    for m,w in gross.groupby('market'):
        part=g[g.market==m]
        w=w[w.eligible]
        summary.append(dict(market=m,n=len(w),changes=(abs(w.change)>1.e-12).sum(),
          abs_mean=abs(w.change).mean(),abs_max=abs(w.change).max(),weight=w.weight_h.mean(),
          hist=w['hist'].mean(),vol=w.vol.mean(),mix=w.mix.mean(),common=len(part),common_eligible=part.eligible.sum(),
          sum_gross=part.effect.sum(),mean_gross=part.effect.mean(),mean_unica=part.vs_unica.mean(),
          wins=(part.effect>0).sum(),losses=(part.effect<0).sum(),
          positive=part.effect.clip(lower=0).sum(),negative=part.effect.clip(upper=0).sum()))
    save(pd.DataFrame(summary),'B_movimenti',False)
    for m in M:
        n=nav[nav.market.eq(m)].copy();f=fills[fills.market.eq(m)].copy();p=pos[pos.market.eq(m)].copy()
        ids={x:i for i,x in enumerate(sorted(set(n.a)|set(n.b)|set(p.ticker)|set(f.ticker)))}
        for frame,cols in [(n,['a','b']),(f,['ticker']),(p,['ticker'])]:
            for col in cols:
                frame[col]=frame[col].map(ids)
                assert frame[col].notna().all()
        for name,frame,cols in [('nav',n,['nav','cash_after','a','b','A','B','multiplier','rebalance','stops','exposure_after','n_held']),
                            ('eseguiti',f,['ticker','kind','notional','fee','volume_flag','low_absent','low_above_open']),
                            ('posizioni',p,['ticker','observed'])]:
            frame[KEY+['date']+cols].round(6).to_csv('results/B_'+name+'_'+m+'.csv.xz',index=False,compression=dict(method='xz',preset=3))
    monthly=data['mesi'].drop(columns=['intervention','decision'])
    save(monthly,'B_mesi')
    metrics=[]
    for keys,path in nav.groupby(KEY):
        m,a,sc=keys
        curve=path.sort_values('date').set_index('date').nav
        assert curve.index.is_unique and curve.index[-1]==h.D
        t=fills[(fills.market==m)&(fills.arm==a)&(fills.scenario==sc)]
        for label,start in h.PERIODS.items():
            cut=curve.loc[start:]
            j=t[t.date>=cut.index[0]]
            r=c.summary(cut)
            metrics.append(dict(market=m,arm=a,scenario=sc,period=label,**r,orders=len(j),fees=j.fee.sum(),
                annual_turnover=(j.notional.abs()/j.date.map(cut)).sum()/(2*r['years'])))
    table=pd.DataFrame(metrics)
    check=table.query('arm in ["UNICA","F7"]').merge(pd.read_csv('results/conto_metriche.csv'),on=KEY+['period'],validate='1:1')
    assert len(check)==96
    for var in ['cagr','maxdd','final','orders','fees','annual_turnover']:
        np.testing.assert_allclose(check[var+'_x'],check[var+'_y'],atol=1.e-9,rtol=0.)
    save(table,'B_metriche',False)
    F=table.set_index(KEY+['period'])
    z=monthly[monthly.scenario=='base'].pivot(index='month',columns=['market','arm'],values='log')
    assert len(z)==58 and not z.isna().any().any()
    cols={};records=[]
    for m in M:
        for a,b in TESTS:
            def delta(key='cagr',sc='base',period='main'):
                return F.at[(m,a,sc,period),key]-F.at[(m,b,sc,period),key]
            logs=z[m,a]-z[m,b]
            assert abs(logs.sum()-delta('log'))<1.e-10
            cols[m,a,b]=12*logs
            records.append(dict(market=m,arm=a,ref=b,delta=delta(),delta_dd=delta('maxdd'),delta_fees=delta('fees'),
                delta_turnover=delta('annual_turnover'),delta_orders=delta('orders'),delta_cost=delta(sc='cost'),
                delta_lag=delta(sc='lag'),delta_joint=delta(sc='joint'),delta_2023=delta(period='since_2023'),
                delta_active=delta(period='active'),total_log=logs.sum(),log_no3=t3.residuo(logs)))
    mat=pd.DataFrame(cols)
    mat.columns.names=['market','arm','ref']
    assert mat.shape==(58,27)
    bands=pd.concat([common_bands(mat,b).reset_index() for b in [6,3,12]],ignore_index=True)
    save(bands,'B_bande',False)
    table=pd.DataFrame(records).merge(bands[bands.block==6],on=['market','arm','ref'],validate='1:1')
    np.testing.assert_allclose(table.estimate,12*table.total_log/table.n,atol=1.e-12)
    save(table,'B_confronti',False)
    print(table.query('arm=="mix"')[['market','ref','delta','delta_dd','delta_joint','delta_2023','lo','hi']].round(7).to_string(index=False))

if __name__=='__main__':
    for name,digest in [('previsioni','0134a7fa5c78cd742e832249c2faf1e2324b4d2ca46a28c24921a65f6f0dbf80'),
                        ('segnali','70951e7616a2bb846a4f6c27421ac8c724991d4675f13c55f6f50f3cfdfaadd4')]:
        assert hashlib.sha256(Path('results/'+name+'.csv').read_bytes()).hexdigest()==digest
    with ProcessPoolExecutor(3) as pool:
        parts=list(pool.map(worker,M))
    evaluate({key:pd.concat([d[key] for d in parts],ignore_index=True) for key in parts[0]})
