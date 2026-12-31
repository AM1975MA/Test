from logit import *
assert (P/'prob.ok').exists() and (P/'replica_prob.ok').exists()
sums=[];bands=[];annual=[];windows=[]
def day(x,t,n):
    cnt=np.bincount(t,minlength=n)
    return np.divide(np.bincount(t,weights=x,minlength=n),cnt,out=np.full(n,np.nan),where=cnt>0)
def run(m):
    a=pd.read_parquet(Q/f'{m}_x5.parquet');a=a[a.puro].copy()
    idx=pd.read_parquet(Q/f'{m}_fattori.parquet').index
    tt=a.t.to_numpy()-a.t.min();jj=pd.factorize(a.j)[0]
    dates=idx[a.t.min():a.t.max()+1];months=np.flatnonzero(~dates.to_period('M').duplicated())
    v=np.isfinite(grid(a,'lungo',tt,jj));cnt=v.sum(1)
    x=features(*[(2*pct(grid(a,k,tt,jj),v)-1)[tt,jj] for k in ('vol','beta','annuo','lungo')])
    comparisons={'storia':{},'base':{}}
    for h in (5,21):
        y=grid(a,'y'+str(h),tt,jj)
        ok=np.isfinite(y)&v;ok&=(ok.sum(1)>=10)[:,None]
        lab=labels(y,ok)[tt,jj]
        pred,win=predict(x,lab,tt,months,h,False,True)
        windows.extend(dict(area=m,**w) for w in win)
        # Controllo di troncamento anche sugli esiti non ancora maturati.
        cut=months[-7];k=tt<cut
        yl=lab[k].copy();yl[tt[k]+1+h>=cut]=np.nan
        test,_=predict(x[k],yl,tt[k],months[months<cut],h)
        np.testing.assert_allclose(pred[k],test,atol=2.e-10,equal_nan=True)
        obs=np.isfinite(pred[:,0,0])&np.isfinite(lab[:,0])
        assert (cnt[tt[obs]]>=10).all() and np.isfinite(pred[obs]).all()
        file=a[['data','j','t']].copy()
        for c,event in enumerate(events):
            scores={}
            file[event]=lab[:,c]
            for i,model in enumerate(models):
                pr=pred[:,i,c];file[event+'_'+model]=pr
                err=(pr[obs]-lab[obs,c])**2
                scores[model]=day(err,tt[obs],len(dates))
                days=np.isfinite(scores[model])
                record=dict(area=m,H=h,evento=event,modello=model,da=dates[days][0].date(),a=dates[days][-1].date(),n=days.sum(),
                       righe=obs.sum(),brier=np.nanmean(scores[model]),prevista=np.nanmean(day(pr[obs],tt[obs],len(dates))),
                       reale=np.nanmean(day(lab[obs,c],tt[obs],len(dates))))
                if model!='comune':
                    # Le soglie dei quinti dipendono solo dalle probabilità disponibili nel giorno.
                    pg=np.full_like(v,np.nan,dtype=float);pg[tt,jj]=pr
                    lo,mid,hi=code(pg,np.isfinite(pg)&v)
                    for tag,group in [('alto',hi),('basso',lo)]:
                        use=obs&group[tt,jj]
                        record[tag+'_prev']=np.nanmean(day(pr[use],tt[use],len(dates)))
                        record[tag+'_vero']=np.nanmean(day(lab[use,c],tt[use],len(dates)))
                sums.append(record)
            for family,base,alt in [('storia','rischio','completo'),('storia','anno','completo'),('base','comune','vol'),('base','vol','rischio'),('base','rischio','anno')]:
                gain=scores[base]-scores[alt]
                comparisons[family][(h,event,base,alt)]=gain
                for year in np.unique(dates[days].year):
                    subset=days&(dates.year==year)
                    annual.append(dict(area=m,H=h,evento=event,base=base,nuovo=alt,anno=year,n=subset.sum(),guadagno=gain[subset].mean()))
        file.to_parquet(Q/f'{m}_prob_{h}.parquet',index=False,compression='zstd')
        print(m,h,'ok',flush=True)
    for family,cols in comparisons.items():
        d=pd.DataFrame(cols,index=dates);d=d.loc[d.notna().any(axis=1).idxmax():]
        d.to_csv(Q/f'giorni_{m}_prob_{family}.csv')
        for b in (42,126):
            mu,se,l,u=boot(d.to_numpy(),block=b)
            for i,(h,event,base,alt) in enumerate(cols):
                bands.append(dict(area=m,H=h,evento=event,base=base,nuovo=alt,blocco=b,guadagno=mu[i],se=se[i],t=mu[i]/se[i],inf=l[i],sup=u[i]))
for m in ('TR','EU','USA'):
    run(m)
    for rows,name in [(sums,'probabilita'),(bands,'brier'),(annual,'brier_anni'),(windows,'finestre_prob')]:save(rows,name)
b=pd.DataFrame(bands)
rows=[]
for h in (5,21):
    for ev in events:
        u=b[(b.H==h)&(b.evento==ev)&(b.nuovo=='completo')&(b.blocco==42)]
        assert len(u)==6
        rows.append(dict(H=h,evento=ev,positivi=(u.guadagno>0).sum(),significativi=(u.inf>0).sum(),passa=(u.inf>0).all()))
save(rows,'criteri_prob')
