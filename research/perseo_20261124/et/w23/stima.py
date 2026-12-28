"""W23. Distanze per paniere, senza accesso ai rendimenti delle varianti."""
import os,sys,hashlib,inspect
from pathlib import Path
assert __debug__
root=Path.cwd()
sys.path.insert(0,str(root/'W21N'))
import stop as S
from stop import M,p,e,pd,np,mp,groups
out=root/'W23/privato'
qdir=out/'distanze'
qdir.mkdir(exist_ok=True,parents=True)
mo=pd.period_range('2022-01','2026-10',freq='M')
def sha(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def panel(m):
    # Le otto variabili selezionate sono sempre ritardate. I prezzi del
    # giorno dell'evento servono solo per costruire target a +5.
    d=np.load(root/'rebuild/senza'/f'grid_{m}d2.npz')
    q={k:d[k] for k in ['dates','tickers','bm','calendar','close','O','L','PC','observed','low_observed','dist']}
    feats,alarm,sigma=S.space['brake'](q,None)
    days=pd.DatetimeIndex(q['dates']); t=q['tickers'][:-2]
    act=cat[cat.market==m].reset_index(drop=True)
    np.testing.assert_array_equal(t,act.ticker.values)
    op,lo,pc,seen,ls=[q[k][:,:-2] for k in ['O','L','PC','observed','low_observed']]
    low=np.where(ls&(lo>0),np.minimum(op,lo),op)
    k,j=np.where(seen&(low<=.945*pc)&(pc>0)&(sigma>0))
    keep=(k+5<len(days))&seen[np.minimum(k+5,len(days)-1),j]
    k,j=k[keep],j[keep]
    s=sigma[k,j]
    ret=op[k+5,j]/np.minimum(op[k,j],.945*pc[k,j])-1
    assert np.isfinite(ret).all()
    ev=pd.DataFrame(dict(market=m,ticker=t[j],date=days[k],mature=days[k+5],
        y_pre=np.select([ret<=-s,ret>=s],[0,2],default=1),**{name:f[k,j] for name,f in zip(p.model.PRE,feats)}))
    # La prima presenza entra nel fit solo nei mesi successivi.
    for g in groups:
        with np.load(root/f'W19/privato/ris/{g}/{m}_B.npz') as z:
            ix=z['target_ids'][9];w=z['target_w'][9]
        r,c=np.where(w>1.e-10);a=ix[r,c]
        assert a.min()>=0 and a.max()<len(t)
        if g!='FULL': assert act[g].values[a].all()
        f=np.full(len(t),len(days),int)
        np.minimum.at(f,a,r)
        ev['first_'+g]=np.r_[days.values,np.datetime64('NaT','ns')][f[j]]
    ev=ev.merge(act[['ticker']+groups[1:]],how='left',on='ticker',validate='m:1')
    # Solo le celle in cui la distanza può davvero discostarsi dal 5,5%.
    per=days.to_period('M')
    sel=(per>=mo[0])&(per<=mo[-1])
    i,j=np.where((sigma>.055/3)&np.isfinite(sigma)&~alarm&sel[:,None])
    x=np.stack([f[i,j] for f in feats],axis=1)
    target=(per.asi8[i],i,j,x,np.clip(3*sigma[i,j],.055,.12),q['dist'],act)
    return ev,target
def run(job):
    g,v=job; rows=[];pars={};coef={}
    t=hist if v=='I' else loc
    member=np.ones(len(t),bool) if g=='FULL' else t[g].to_numpy(bool)
    first=t['first' if v=='I' else 'first_'+g].values
    mature=t.mature.values

    y=t.y_pre.to_numpy(int)
    for mon in mo:
        cut=mon.start_time.to_datetime64()
        ix=np.flatnonzero(member&(mature<cut)&(first<cut))
        assert np.all(member[ix]) and np.all(first[ix]<cut) and np.all(mature[ix]<cut)
        a=t.iloc[ix]
        status=len(np.unique(y[ix]))==3 and a.date.nunique()>=40
        rows.append((g,v,str(mon),len(ix),a.date.nunique(),int(status),str(max(first[ix]))[:10],str(max(mature[ix]))[:10],sha(ix)))
        if not status:continue
        w=1./a.groupby('date').date.transform('size').to_numpy()
        mu,sd,b,prior=p.model.fit(a[p.model.PRE].to_numpy(float),y[ix],w)
        if v=='I' and g=='FULL':
            ref=params.loc[mon.start_time].loc[['intercept']+p.model.PRE]
            for u,old in [(mu,ref.center.values[1:]),(sd,ref.scale.values[1:]),(b,ref[p.model.CLASSES].values)]:
                np.testing.assert_allclose(u,old,rtol=0,atol=1.e-10)
        if mon.month==1 or mon==mo[-1]:
            # Verifica su tabella troncata, senza righe complementari né future.
            allowed=member&(mature<cut)&(first<cut)
            z=t.loc[allowed,['date',*p.model.PRE,'y_pre']].copy()
            dt,inv,cnt=np.unique(z.date,return_inverse=True,return_counts=True)
            test=p.model.fit(z[p.model.PRE].values,z.y_pre.to_numpy(int),1./cnt[inv])
            for new,old in zip(test,[mu,sd,b,prior]):np.testing.assert_allclose(new,old,atol=1e-10,rtol=0)
        pars[mon.ordinal]=(mu,sd,b)
        coef['m'+str(mon.ordinal)]=np.r_[mu,sd,b.ravel()]
    for m in M:
        n,i,j,x,possible,orig,act=grid[m]
        allowed=np.ones(len(j),bool) if g=='FULL' else act[g].values[j]
        dist=np.full(orig.shape,.055)
        for k,arg in pars.items():
            sl=np.flatnonzero((n==k)&allowed)
            prob=p.model.predict(x[sl],*arg)
            use=sl[prob[:,0]-prob[:,2]<.1]
            dist[i[use],j[use]]=possible[use]
        if g=='FULL' and v=='I':np.testing.assert_allclose(dist[:-1],orig[:-1],atol=1.e-12,rtol=0)
        if g!='FULL':assert np.all(dist[:,:-2][:,~act[g].values]==.055)
        coef[m]=dist
    np.savez_compressed(qdir/f'{g}_{v}.npz',**coef)
    print(g,v,len(pars),flush=True)
    return rows
if __name__=='__main__':
    cat=pd.read_csv(root/'W17/privato/universo.csv',keep_default_na=False)
    params=pd.read_csv(root/'rebuild/senza/param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
    hist=pd.concat([p.model.features(m,'main')[2] for m in M],ignore_index=True)
    hist=hist[hist.y_pre.notna()].merge(cat[['market','ticker']+groups[1:]],how='left',on=['market','ticker'],validate='m:1')
    assert not hist[groups[1:]].isna().any().any()
    grid={};ev=[]
    for m in M:
        a,grid[m]=panel(m);ev.append(a)
    loc=pd.concat(ev,ignore_index=True)
    assert not loc[groups[1:]].isna().any().any()
    print('Eventi',len(hist),len(loc),flush=True)
    jobs=[(g,v) for g in groups for v in ['I','A']]
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        outrows=pool.map(run,jobs,chunksize=1)
    df=pd.DataFrame([r for tab in outrows for r in tab],columns='gruppo fonte mese n date stimato ultima_ammissione ultimo_target sha_righe'.split())
    df.to_csv(out/'fit.csv',index=False)
    base=pd.read_csv(root/'W21N/privato/stima_stop.csv')
    check=df.query("fonte=='I' and mese>='2024-01'").merge(base,on=['gruppo','mese'],validate='1:1')
    assert len(check)==1054 and (check.n==check.n_locale).all()
    print(df.groupby('fonte').agg({'n':['size','min','max'],'stimato':'sum'}))
