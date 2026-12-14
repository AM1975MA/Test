"""Frozen ET09 engine. ET07 counterfactuals and full path comparisons."""
from input08 import *
RULES=['UNICA','MarketOff','R8','F8','R9','F9','SenzaCurva','Valore','Persistenza','ET10','DecileRischio','DecileValore']
@lru_cache(maxsize=3)
def pred(m):
    with np.load(R/(m+'_pre.npz')) as x:return {k:x[k] for k in x.files}
def distance(c,r,lag=0):
    d=np.full_like(c.q['O'],.055)
    if r!='UNICA':
        z=np.where((~c.ma)&np.isfinite(c.sig),np.clip(c.sig*3,.055,.12),.055)
        if r!='MarketOff':z[pred(c.m)[r][:len(d)]]=.055
        d[:,:-2]=z
    if lag:d=np.vstack([np.full(d.shape[1],.055),d[:-1]])
    d[:c.start]=.055
    return d
def simulate(m,period,r,sc,replacements=()):
    c=data(m,period);i=c.start
    bps,lag,slip=CASES[sc]
    q,t=flussi.delayed(c.q,c.tape) if lag else (c.q.copy(),c.tape)
    d=distance(c,r,lag)
    for k,j in replacements:
        assert d[k,j]>.055
        d[k,j]=.055
    q['_u93_distance']=d;q['_u93_entry']=False
    q['_reentry_controller']=reentry.Controller('SHOCK_DEPTH',reentry.Inputs(q,c.bm),lag)
    stops=[];trades=[]
    book=engine(q,q['events'],policy='IMMEDIATE',risk_on=True,fee=0.,fast_stop=True,ordinary_alarm=False,
                lock_days=3,exposure_timing='PREVIOUS',stop_timing='PREVIOUS',broker=dict(initial=10000.,ticket=1.,impact=bps/10000),
                stop_friction=slip/10000,event_log=stops,broker_log=trades,selection_hook=lambda k,*args:t[k].copy())
    nav,fills,err=flussi.equity_check(q,book,trades,stops,bps)
    a=flussi.reconcile(pd.DataFrame(q['O'],columns=q['tickers'],index=c.days),fills,bps)
    err=max(float(err),np.max(abs(nav-a['nav'])));assert err<1e-7
    f=fills[fills.date>=BEGIN].copy()
    s=pd.DataFrame([dict(date=c.days[e['signal_index']],**e) for e in stops if e['signal_index']>=i])
    assert len(s)==(f.kind=='STOP').sum()
    checks=dict(error=err,blocked=book['ledger'][i:,11].sum(),stale=book['ledger'][i:,20].sum(),positions=(a['quantity']>1.e-7).sum(1).max(),
                min_cash=a['cash'].min(),orders=len(f),stops=len(s),fees=f.fee.sum(),turnover=(f.notional.abs()/f.date.map(pd.Series(nav,index=c.days))).sum(),
                exposure=np.mean(((a['quantity'][i:-1,:-2]*q['O'][i:-1,:-2]).sum(1)/nav[i:-1])))
    before=a['quantity'].copy()
    sales=fills[fills.kind=='STOP']
    ii=c.days.get_indexer(sales.date);jj=pd.Index(q['tickers']).get_indexer(sales.ticker)
    np.add.at(before,(ii,jj),-sales.notional/sales.price)
    return nav,fills,s,checks,before
def metrics(days,v):
    y=(days[-1]-days[0]).days/365.2425
    rr=v[1:]/v[:-1]-1;dd=v/np.maximum.accumulate(v)-1
    n=int(np.ceil(len(rr)*.05))
    best=0;run=0
    for d in dd:
        run=run+1 if d<0 else 0;best=max(best,run)
    return dict(cagr=(v[-1]/v[0])**(1/y)-1,mdd=dd.min(),underwater=best,worst1=rr.min(),worst5=(v[5:]/v[:-5]-1).min(),
                es5=np.partition(rr,n-1)[:n].mean(),capital=10000*v[-1]/v[0])
def job(args):
    m,r,sc=args;c=data(m);days=c.days[c.start:];lag=CASES[sc][1]
    full,f,s,a,b=simulate(m,'main',r,sc)
    v=full[c.start:]
    ident=dict(market=m,rule=r,scenario=sc)
    err=np.nan;cut=np.nan
    if r in ['UNICA','MarketOff','F9','R9']:
        base=read(D/(m+'_ref.csv.gz')).set_index('date')
        assert base.index.equals(days)
        err=np.max(abs(v-base[r+'__'+sc].values))
        assert err<1e-7,(m,r,sc,err)
    if sc=='base':
        w,ff,*_=simulate(m,'cut',r,sc)
        pd.testing.assert_frame_equal(f[f.date<CUT].reset_index(drop=True),ff,rtol=0,atol=1e-7)
        cut=np.max(abs(full[:len(w)]-w));assert cut<1e-7
    orig=distance(c,M,lag)
    ids=pd.Index(c.q['tickers']).get_indexer(s.ticker)
    s['base_distance']=orig[s.signal_index,ids]
    s['tighter']=s.threshold<s.base_distance-1.e-12
    s['effective']=s.tighter&(c.q['O'][s.signal_index,ids]>(1-s.base_distance)*c.q['PC'][s.signal_index,ids])
    armed=((distance(c,r,lag)<orig)&(b>1.e-8))
    return dict(**ident,**metrics(days,v),**a,ref=err,prefix=cut,armed=armed.sum(),tighter=s.tighter.sum(),effective=s.effective.sum()),v,f.assign(**ident),s.assign(**ident)
@lru_cache(maxsize=6)
def bench(m,sc):
    return simulate(m,'main',M,sc)
def opportunities(m,sc='base'):
    c=data(m);q=c.q;lag=CASES[sc][1]
    wide=distance(c,M,lag);op=q['O'];prev=q['PC']
    nav,_,_,_,qty=bench(m,sc)
    low=np.where(q['low_observed'],np.minimum(op,q['L']),op)
    mask=(qty>1.e-8)&q['observed']&(low<=prev*.945)&(prev>0)
    mask[:c.start]=False;mask[-1]=False;mask[:,-2:]=False
    k,j=np.where(mask);w=wide[k,j]
    why=np.select([w<=.055,op[k,j]<=prev[k,j]*(1-w)],['protected','gap'],default='eligible')
    pp=pred(m)
    tab=pd.DataFrame(dict(market=m,scenario=sc,date=c.days[k],k=k,j=j,ticker=q['tickers'][j],why=why,
                sigma=c.sig[k-lag,j],initial_weight=qty[k,j]*op[k,j]/nav[k],distance=w,opening=op[k,j],
                wide_hit=low[k,j]<=prev[k,j]*(1-w),tight_price=np.minimum(prev[k,j]*.945,op[k,j]),
                **{name:value[k-lag,j] for name,value in pp.items()}))
    return tab
def paired(z):
    m,sc,k,j=z;c=data(m)
    base,bf,bs,_,_=bench(m,sc)
    nav,f,s,a,_=simulate(m,'main',M,sc,[(k,j)])
    ticker=c.q['tickers'][j]
    assert len(s[(s.signal_index==k)&(s.ticker==ticker)])==1
    assert np.max(abs(nav[:k+1]-base[:k+1]))<1.e-7
    assert abs(nav[k]-base[k])<1.e-7
    out=dict(market=m,scenario=sc,k=k,j=j,error=a['error'])
    for h in (1,5,21):
        if k+h>=len(nav):continue
        origin=base[k]
        bv=base[k:k+h+1]/origin-1;nv=nav[k:k+h+1]/origin-1
        delta=nv[-1]-bv[-1];saved=nv.min()-bv.min()
        def fees(o):return o.loc[(o.date>=c.days[k])&(o.date<c.days[k+h]),'fee'].sum()/origin
        for key,val in dict(mature=c.days[k+h],end_base=bv[-1],end_tight=nv[-1],floor_base=bv.min(),floor_tight=nv.min(),delta=delta,saved=saved,fee_delta=fees(f)-fees(bf)).items():
            out[key+str(h)]=val
    return out
def main():
    alltab=[];orders=[];sales=[];series={m:{} for m in MARKETS}
    tasks=list(itertools.product(MARKETS,RULES,CASES))
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for i,(a,v,f,s) in enumerate(pool.map(job,tasks)):
            alltab.append(a);orders.append(f);sales.append(s);series[a['market']][a['rule']+'__'+a['scenario']]=v
    for m in MARKETS:
        c=data(m)
        save(pd.DataFrame(dict(date=c.days[c.start:],**series[m])),m+'_serie.csv.gz')
    save(pd.DataFrame(alltab),'conti.csv');save(pd.concat(orders),'ordini.csv.gz');save(pd.concat(sales),'stop.csv.gz')
    print('conti',len(alltab),flush=True)
    a=pd.concat([opportunities(m,sc) for m in MARKETS for sc in CASES],ignore_index=True)
    ev=read(R/'cadute.csv.gz')
    a=a.merge(ev[['market','date','ticker','ret5','ret21','persistent','pure','systemic','proxy']],how='left',on=['market','date','ticker'],validate='m:1',indicator=True)
    assert a._merge.eq('both').all()
    save(a,'occasioni.csv')
    print(a.groupby(['scenario','market','why']).size(),flush=True)
    jobs=list(a.loc[a.why=='eligible',['market','scenario','k','j']].itertuples(index=False,name=None))
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        out=list(pool.map(paired,jobs))
    d=a[a.why=='eligible'].merge(pd.DataFrame(out),on=['market','scenario','k','j'],validate='1:1')
    save(d,'controfattuali.csv')
    print('paired',len(d),flush=True)
if __name__=='__main__':main()
