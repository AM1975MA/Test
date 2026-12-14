from residui import *
def hold(x):
    q=x.a['quantity'].copy()
    f=x.f[x.f.kind=='STOP']
    np.add.at(q,(x.c.days.get_indexer(f.date),pd.Index(x.q['tickers']).get_indexer(f.ticker)),-f.notional/f.price)
    assert q.min()>-1e-7
    return q[:,:-2]
def impact(x,y,i):
    d=x.c.days;last=len(d)-1
    assert np.max(abs(x.nav[:i+1]-y.nav[:i+1]))<1e-7
    out=dict(error=y.err,cagr_delta=metrics(y)['cagr']-metrics(x)['cagr'])
    nextplan=next(iter(np.flatnonzero(x.q['events'] & (np.arange(len(d))>i))),None)
    for txt,k in [('5',i+5),('plan',nextplan),('21',i+21)]:
        if k is None or k>last:continue
        out.update({'through_'+txt:d[k],'nav_'+txt:(y.nav[k]-x.nav[k])/x.nav[i],
          'low_'+txt:(y.nav[i:k+1].min()-x.nav[i:k+1].min())/x.nav[i]})
    return out
def daybook(m):
    x=run('D2',m,'E14','base');h=x.h
    d=x.c.days;names=x.q['tickers'][:-2]
    cut=slice(None,-2);q=x.q
    o,l,pc=[q[v][:,:-2] for v in ('O','L','PC')]
    low=np.where(q['low_observed'][:,:-2],np.minimum(o,l),o)
    qty=hold(x);own=qty>1.e-7
    live=np.broadcast_to(((d>=BEGIN)&(d<END))[:,None],o.shape)
    held=own&live
    selected=live&h.active
    valid=live&h.valid&h.active
    st=np.zeros_like(live)
    for e in x.st:st[e['signal_index'],list(names).index(e['ticker'])]=True
    assert np.array_equal(st&live,held&(low<=pc*(1-h.ds['E14']))&q['observed'][:,:-2])
    s=x.c.sig;vv=variances('D2',m)
    dist={**h.ds,**{r:z.dist for r,z in vv.items()}}
    forecasts={'Totale':s,'Coda':s*h.a,'Paniere':s*h.median,**{r:z.sig*z.ratio for r,z in vv.items()}}
    scores=[];events=[]
    def evaluate(mask,t,subject):
        loss=h.adv[mask];base=s[mask]
        for name,est in forecasts.items():
            f=est[mask]
            if not len(f):continue
            under=loss-3*f
            pin=np.where(under>=0,.99*under,-.01*under)
            scores.append(dict(market=m,ticker=t,group=subject,measure=name,n=len(f),sigma=f.mean(),
                ratio=np.median(f/base),explained=np.mean(1-(f/base)**2),miss=np.mean(under>0),loss=pin.mean()))
    for label,mask in [('attivi',valid),('detenuti',valid&held)]:
        evaluate(mask,'*',label)
        for j,t in enumerate(names):
            local=np.where(mask[:,j])[0];evaluate((local,np.full(len(local),j)),t,label)
    i,j=np.where(held)
    tb=pd.DataFrame(dict(market=m,date=d[i],known=d[i-1],ticker=names[j],k=i,j=j,active=h.active[i,j],measured=h.valid[i,j],
       weight=qty[i,j]*o[i,j]/x.nav[i],pc=pc[i,j],open=o[i,j],low=low[i,j],sigma=s[i,j],moto=vv['Moto'].sig[i,j],
       innovation=vv['Innovazione'].sig[i,j],marketres=vv['Mercato'].sig[i,j],a=h.a[i,j],q99=h.quant[i,j],n=h.n[i,j],
       floor=.055*h.a[i,j],ceiling=.12*h.a[i,j],hist_low=h.nl[i,j],hist_high=h.nr[i,j],
       economic_floor=.055-.015*h.left[i,j],economic_ceiling=.12+.03*h.right[i,j],
       **{'d_'+k:v[i,j] for k,v in dist.items()}))
    def fill(d):return np.where(tb.low<=tb.pc*(1-d),np.minimum(tb.open,tb.pc*(1-d)),0.)
    now=fill(tb.d_E14)
    for r in dist:
        new=fill(tb['d_'+r]);diff=abs(now-new)>1.e-9
        tb['change_'+r]=diff
        for row in tb[diff].itertuples():
            orig=now[row.Index];alt=new[row.Index]
            events.append(dict(market=m,rule=r,k=row.k,j=row.j,ticker=row.ticker,date=row.date,
                dist=row.d_E14,trial=getattr(row,'d_'+r),old_fill=orig,new_fill=alt,weight=row.weight,
                kind='evitato' if alt==0 else 'aggiunto' if orig==0 else 'prezzo'))
    ticker=[]
    for j,t in enumerate(names):
        b=tb[tb.ticker==t];sel=b[b.active];mask=selected[:,j]&np.isfinite(s[:,j])
        row=dict(market=m,ticker=t,active_days=mask.sum(),estimated_days=(mask&np.isfinite(h.quant[:,j])).sum(),
            held=len(b),held_active=len(sel),factor=np.mean(h.a[mask,j]) if mask.any() else np.nan,
            min_limit=np.mean(.055*h.a[mask,j]) if mask.any() else np.nan,max_limit=np.mean(.12*h.a[mask,j]) if mask.any() else np.nan)
        for r,v in dist.items():
            row['mean_'+r]=v[mask,j].mean() if mask.any() else np.nan
            row['trades_'+r]=b['change_'+r].sum()
        ticker.append(row)
    eco=[]
    for side,arr in [('floor',h.dl),('ceiling',h.dr)]:
        for i,j in zip(*np.where(arr)):
            eco.append(dict(market=m,date=d[i],ticker=names[j],side=side,outcome=d[i+5],available=d[i+6] if i+6<len(d) else None,gain=arr[i,j]))
    return tb,scores,ticker,events,eco
@lru_cache(maxsize=3)
def frozen(m):return run('D2',m,'E14','base')
def isolated(e):
    m=e['market'];k=e['k'];j=e['j'];x=frozen(m)
    y=run('D2',m,'E14','base',override=(k,j,e['trial']))
    return dict(**e,**impact(x,y,k))
def wait(m):
    x=frozen(m);cases=[];d=x.c.days
    for s in exits(x):
        if not s.get('weak',False) or s.get('buy_i')!=s.get('decision'):continue
        assert s['decision']==s['k']+s['due']
        y=run('D2',m,'Attesa','base',only=(s['k'],s['j']))
        assert sum(u.get('delayed',0) for u in y.ctrl.log.values())==1
        e=next(u for u in exits(y) if u['k']==s['k'] and u['j']==s['j'])
        cases.append(dict(market=m,stop=s['stop'],ticker=s['ticker'],review=s['buy'],after=e['buy'],deep=s['deep'],
              original_restop=s['recidive_5'],later_restop=e['recidive_5'],**impact(x,y,s['decision'])))
    return cases
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(daybook,MARKETS))
    save(pd.concat([z[0] for z in out],ignore_index=True),'posizioni.csv.gz')
    for k,name in enumerate(['previsione.csv','ticker.csv','decisioni.csv','storico_esiti.csv'],1):
        save(pd.DataFrame(sum([z[k] for z in out],[])),name)
    events=sum([z[3] for z in out],[])
    unique={(e['market'],e['k'],e['j'],e['trial']):e for e in events}
    print('decisioni',len(events),'singole',len(unique),flush=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        vals=list(pool.map(isolated,unique.values(),chunksize=6))
        w=list(pool.map(wait,MARKETS))
    ix=dict(zip(unique,vals))
    save(pd.DataFrame([{**ix[e['market'],e['k'],e['j'],e['trial']],**e} for e in events]),'effetti.csv')
    save(pd.DataFrame(sum(w,[])),'attesa.csv')
    print('controllo rientri',len(sum(w,[])),flush=True)
