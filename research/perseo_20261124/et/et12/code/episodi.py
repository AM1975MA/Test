from motore12 import *
@lru_cache(maxsize=3)
def normal(m,r,sc):
    return scenario('D2',m,r,sc)
def summary(m,r,sc,k,e,j):
    u=prepare('D2',m);c=u.c;d=c.days;ticker=c.q['tickers'][j];s=u.std
    raw=np.flatnonzero(s.hit[:k+1,j])[-1];rec=np.flatnonzero(s.rebound[k:e+1,j])+k
    assert k>=c.start and e<u.n
    lag=CASES[sc][1];start=k+lag;end=e+lag
    z=normal(m,r,sc);normal_t=c.tape
    sub=normal_t.copy();base=proposal('D2',m,'Senza');sub[k:e]=base[k:e]
    assert np.all(s.visible[k:e].sum(1)==1)
    def copy(change,when=k):
        tmp=normal_t.copy()
        if when<e:tmp[when:e]=change[when:e]
        return tmp
    def run(t):
        if np.array_equal(t,normal_t):return z
        if np.array_equal(t,sub):return omit
        return scenario('D2',m,r,sc,custom=t)
    omit=scenario('D2',m,r,sc,custom=sub)
    res=run(copy(proposal('D2',m,'Residuo')))
    short=run(copy(base,k+5))
    early=run(copy(base,rec[0])) if len(rec) else z
    cap=run(copy(proposal('D2',m,'Limitata')))
    tests=[('standard',z),('nessuna',omit),('residuo',res),('cinque',short),('subito',early),('limitata',cap)]
    pair=set(u.ids[k]);other=int((pair-{j}).pop())
    plans=np.flatnonzero(c.q['events'] & (np.arange(u.n)>k))
    until=plans[0]+lag if len(plans) else -1
    assert 0<until<len(d) and end<len(d)
    f=z.f;offer=f[(f.date==d[start])&(f.ticker==ticker)&(f.kind=='REBALANCE')]
    after=f[(f.date>=d[end])&(f.ticker==ticker)&(f.kind=='REBALANCE')&(f.notional>0)]
    held=z.a['quantity'][start-1,j]*z.q['O'][start,j]/z.nav[start]
    active=(e<u.n and j in u.ids[e])
    info=dict(market=m,reference=r,scenario=sc,ticker=ticker,k=k,j=j,signal=d[raw],last_close_used=d[raw-1],review=d[k],
              action=d[start],wait=k-raw,confirmed=s.broken[k,j],days=e-k,end=d[end],next_plan=d[until],
              recovery=d[rec[0]] if len(rec) else None,release_wait=e-rec[0] if len(rec) else np.nan,
              reason=('recupero' if active else 'fuori coppia'),unit_weight=base[k,j],weight_before=held,
              other=c.q['tickers'][other],other_plan=base[k,other],other_reduced=normal_t[k,other],
              sold=(offer.notional<0).any(),had_position=held>1.e-9,blocked=z.book['ledger'][start,11],
              actual_buy=after.date.iloc[0] if active and len(after) else None,
              draw_signal=1-u.prev[raw,j]/s.peak[raw,j],width_signal=u.width[raw,j],
              draw_review=1-u.prev[k,j]/s.peak[k,j],width_review=u.width[k,j],
              recovery_same=early is z,limit_same=cap is z)
    levels=[];trades=[]
    for name,x in tests:
        assert max(abs(x.nav[:start+1]-z.nav[:start+1]))<1.e-7
        out=dict(market=m,reference=r,scenario=sc,ticker=ticker,review=d[k],action=d[start],treatment=name,error=x.err)
        for label,idx in [('5',start+5),('end',end),('plan',until),('21',start+21),('last',u.n-1)]:
            if idx>=u.n:continue
            val=x.nav[start:idx+1]/z.nav[start]-1
            g=x.f[(x.f.date>=d[start])&(x.f.date<d[idx])]
            out.update({'nav_'+label:val[-1],'low_'+label:val.min(),'orders_'+label:len(g),'fee_'+label:g.fee.sum()/z.nav[start]})
        levels.append(out)
        if sc=='base':
            f1=x.f[(x.f.date>=d[start])&(x.f.date<d[max(end,until,start+5)])]
            trades.append(f1.assign(market=m,reference=r,scenario=sc,subject=ticker,review=d[k],treatment=name))
    a,b,p,h,i,l=levels
    for label in ('5','end','plan','21','last'):
        if 'nav_'+label not in a:continue
        for key in ('low','nav'):
            v=key+'_'+label
            # The first three increments telescope exactly, on one common initial wealth.
            info['trail_'+v]=a[v]-b[v]
            info['suspension_'+v]=p[v]-b[v]
            info['resize_'+v]=a[v]-p[v]
            assert abs(info['trail_'+v]-info['suspension_'+v]-info['resize_'+v])<1.e-10
            info['early_gain_'+v]=i[v]-a[v]
            info['five_gain_'+v]=h[v]-a[v]
            info['cap_gain_'+v]=l[v]-a[v]
        info['cost_'+label]=a['fee_'+label]-b['fee_'+label]
        info['orders_'+label]=a['orders_'+label]-b['orders_'+label]
    info['post5']=info['trail_nav_end']-info['trail_nav_5'] if e>k+5 else np.nan
    return info,levels,trades
def job(args):
    m,r,sc=args;u=prepare('D2',m)
    return [summary(m,r,sc,k,e,j) for k,e,j in spans(u.std.visible) if k>=u.c.start]
def signals():
    a=[];b=[];c=[]
    for m in MARKETS:
        u=prepare('D2',m);days=u.c.days;names=u.c.q['tickers'];s=u.std
        ii,jj=np.where(s.hit|s.rebound|s.visible|u.con.cancel)
        for k,j in zip(ii,jj):
            a.append(dict(market=m,date=days[k],ticker=names[j],previous=days[k-1],entry=s.basis[k,j],peak=s.peak[k,j],price=u.prev[k,j],
                width=u.width[k,j],review=u.review[k],broken=s.broken[k,j],hit=s.hit[k,j],recovery=s.rebound[k,j],blocked=s.state[k,j],
                visible=s.visible[k,j],cancel=u.con.cancel[k,j],visible_confirm=u.con.visible[k,j]))
        p=u.dec.copy()
        for row in p.itertuples():
            k=row.k;ids=[row.fav,row.other]
            ix=np.flatnonzero(u.c.q['events']&(np.arange(u.n)>k))
            data=row._asdict();data.pop('Index')
            for name,j in [('5',k+5),('plan',ix[0] if len(ix) else u.n)]:
                if j>=u.n:continue
                if not all(np.all(u.c.q['observed'][t,ids]&(u.b['volume'][t,ids]>0)) for t in (k,j)):continue
                g=u.c.q['O'][j,ids]/u.c.q['O'][k,ids]-1
                data['end'+name]=days[j];data['spread'+name]=g[0]-g[1]
                data['effect'+name]=(1/12)*(g[1]-g[0]) if row.cut else 0.
            b.append(data)
        for k in range(u.c.start,u.n-1):
            t=proposal('D2',m,'Stabile')[k];o=u.c.tape[k]
            if np.max(abs(t-o))>1.e-10:
                c.append(dict(market=m,date=days[k],target_A=t[u.ids[k,0]],original_A=o[u.ids[k,0]],review=u.review[k],plan=u.c.q['events'][k]))
    save(pd.DataFrame(a),'segnali_trail.csv');save(pd.DataFrame(b),'stabilita.csv');save(pd.DataFrame(c),'pesi_modificati.csv')
if __name__=='__main__':
    signals()
    with ProcessPoolExecutor(max_workers=5) as pool:
        out=sum(pool.map(job,product(MARKETS,['UNICA','F8'],CASES)),[])
    save(pd.DataFrame([i[0] for i in out]),'episodi.csv')
    save(pd.DataFrame(sum([i[1] for i in out],[])),'scenari_episodi.csv')
    save(pd.concat(sum([i[2] for i in out],[])),'ordini_episodi.csv.gz')
    print(len(out),'confronti appaiati',flush=True)
