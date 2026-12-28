"""Seconda formulazione delle previsioni, cronologia e omissioni dei veti di W31B."""
from conti31 import *
from titoli import extra
def conf(x,y):
    np.testing.assert_allclose(x,y,atol=2.e-11,rtol=0,equal_nan=True)
def audit(g,m):
    a=np.load(out/f'test_{g}_{m}.npz');b=np.load(out/f'b_{g}_{m}.npz')
    z=np.load(out/f'seg_{g}_{m}.npz');mo=a['mo'];n=mo[-1];keep=z['keep'];cc=len(keep)
    ids=z['BP_ids'];dates=pd.DatetimeIndex(a['dates'])
    v=a['intero'][0,0];week=a['weekly'];x=a['X'];full=a['allp'];chosen=a['pred']
    pred5=b['pre5'];dd=b['date5'];fit=b['fit5'];beta=b['beta5'];st=a['st']
    # Le sole etichette scadute sono ricostruite a partire dal patrimonio in ordine di data.
    tim=a['fit'];h=0;cv=0;maxerr=0
    for i,(start,t,last,k,sel) in enumerate(tim):
        train=np.flatnonzero(week+21<=start-5);tt=week[train]
        assert len(train)==t and tt[-1]+21==last and last<start
        te=(week>=start)&(week<mo[mo.searchsorted(start)+1])
        y=np.log(v[tt+21])-np.log(v[tt])
        u=x[train];s=u.std(0)
        def norm(xx):return np.clip((xx-u.mean(0))/np.where(s>1.e-9,s,1),-3,3)
        f=norm(u);mat=f-f.mean(0);w=norm(x[te])-f.mean(0)
        est=[]
        for lam in (.1,1,10):
            co=np.linalg.lstsq(np.vstack([mat,np.eye(10)*np.sqrt(t*lam)]),np.r_[y-y.mean(),np.zeros(10)],rcond=None)[0]
            est.append(y.mean()+w@co)
        est=np.column_stack(est+[np.full(te.sum(),y.mean())])
        conf(full[te],est)
        hist=np.flatnonzero(np.isfinite(full[train,0]))[-78:]
        j=np.linalg.norm(full[train[hist]]-y[hist,None],axis=0).argmin() if len(hist)>=26 else 1
        assert j==sel and k==len(hist)
        conf(est[:,j],chosen[te]);h+=te.sum();cv+=int(len(hist)>=26)
    assert h==np.isfinite(chosen).sum()
    # Previsioni a cinque sedute con una seconda costruzione dei dati e dei momenti centrati.
    l,ap=prices[m];k=np.flatnonzero(keep);o=cc
    def row(t):
        L=l[:t];row=L[-1,k]
        a,c,d=[row-L[-1-i,k] for i in [5,21,63]]
        rets=np.diff(L[-22:,k],axis=0);sd=np.nanstd(rets,0,ddof=1)
        breadth=np.mean(c[np.isfinite(c)]>0)
        u=np.column_stack([a/.03,c/.06,d/.12,sd/.02,np.full(len(k),3*(breadth-.5)),np.full(len(k),np.nanmedian(c)/.06)])
        use=np.isfinite(u).all(1)&(np.isfinite(rets).sum(0)>=14)
        return np.clip(u,-4,4),use
    # In questa copia l'indice della chiusura coincide con l'apertura del giorno.
    # Per conservare la storia anteriore a gennaio si aggiunge l'offset a t.
    delta=len(l)-len(ap)
    ii=0;moment=[];score=[];history={};ncv=0;nr=0
    for i,(start,t,last,count,sel) in enumerate(fit):
        while ii<len(week) and week[ii]+5<=start-5:
            day=week[ii];ii+=1
            X,ok=row(day+delta);y=np.log(ap[day+5,k])-np.log(ap[day,k])
            good=ok&np.isfinite(y)
            if good.sum()<10:continue
            X=X[good];y=y[good]
            u=np.column_stack([X,y]);center=u.mean(0)
            moment.append([center,np.cov(u,rowvar=False,ddof=0)])
            if day in history:
                mu,co=history[day]
                val=mu[6]+(X-mu[:6])@co.T
                score.append(((val-y[:,None])**2).mean(0))
        assert t==len(moment) and last==week[ii-1]+5 and last<=start-5
        mu=np.mean([p[0] for p in moment],axis=0)
        cov=np.mean([p[1]+np.outer(p[0]-mu,p[0]-mu) for p in moment],axis=0)
        co=np.array([np.linalg.lstsq(cov[:6,:6]+np.eye(6)*lam,cov[:6,6],rcond=None)[0] for lam in [.1,1.,10.]]+[np.zeros(6)])
        cc0=np.r_[mu,co.flatten()]
        maxerr=max(maxerr,abs(cc0-beta[i]).max());conf(cc0,beta[i])
        j=np.sum(score[-52:],0).argmin() if len(score)>=13 else 1
        assert j==sel and min(52,len(score))==count;ncv+=int(len(score)>=13)
        finish=mo[mo.searchsorted(start)+1]
        for day in dd[(dd>=start)&(dd<finish)]:
            X,ok=row(day+delta);est=np.full(cc+2,np.nan)
            est[k[ok]]=mu[6]+(X[ok]-mu[:6])@co[sel]
            conf(est[ids[day]],pred5[day])
            history[day]=(mu,co);nr+=1
    # Tutti i titoli effettivamente attivi devono soddisfare la soglia nella prova COSTO.
    ww=a['weight'][6];mask=(ww>0).any(1)&((pred5<np.log(.9965))|(ww<=0)).all(1)
    same(ww*(~mask[:,None]),b['weight'][extra.index('COSTO')])
    starts=np.flatnonzero(mask&~np.r_[False,mask[:-1]]);ends=np.flatnonzero(mask&~np.r_[mask[1:],False])+1
    # Controllo dell'effetto del singolo periodo, a parità di stato del conto.
    episodes=[]
    if g=='FULL':
        with np.load(out/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
        ss=np.vstack([st,[0,0]])
        aa=np.vstack([ww,[0.,0.]])
        tail=(z['BP_mode'],z['BP_br'],z['BP_cap'],z['BP_shock'],np.where(ss==1,.85,1.),np.select([ss==2,(ss==1)|(ss==3)],[1,-1],0))
        weights=aa.copy();weights[:n][mask]=0.
        for scidx,sc in enumerate(scenari[:2]):
            ref=b['intero'][extra.index('COSTO'),scidx]
            test=run(m,(ids,weights,*tail),0,n,sc,np.zeros(n+1,bool))[0]
            same(test,ref)
            for ini,fine in zip(starts,ends):
                w=weights.copy();w[ini:fine]=aa[ini:fine]
                old=run(m,(ids,w,*tail),0,n,sc,np.zeros(n+1,bool))[0]
                same(old[:ini+1],ref[:ini+1])
                begin=ini+scidx;finish=min(n,fine+scidx)
                def rend(v):return 100*(v[finish]/v[begin]-1)
                def cagr(v):return 100*((v[-1]/v[0])**(365.2425/(dates[n]-dates[0]).days)-1)
                episodes.append([m,sc,str(dates[ini].date()),str(dates[fine].date()),fine-ini,rend(ref),rend(old),cagr(ref)-cagr(old),cagr(old)])
    a.close();b.close();z.close()
    return [g,m,len(tim),cv,h,len(fit),ncv,nr,maxerr,len(starts),mask.sum()],episodes
def batch(g):
    return [audit(g,m) for m in M]
if __name__=='__main__':
    s.setup_market();prices={}
    for m in M:
        with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
            days=pd.DatetimeIndex(raw['dates']);ds=pd.DatetimeIndex(conto.carica(m)['dates']);o=days.get_loc(ds[0])
            assert days[o:o+len(ds)].equals(ds) and o>64
            prices[m]=(np.log(raw['close'][o-64:o+len(ds)]),raw['open'][o:o+len(ds)])
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(batch,groups if len(sys.argv)==1 else sys.argv[1:],chunksize=1),[])
    a=pd.DataFrame([r for r,e in x],columns='gruppo area fit21 cv21 stime21 fit5 cv5 stime5 errore_max episodi durata'.split())
    b=pd.DataFrame(sum([e for r,e in x],[]),columns='area scenario inizio fine_esclusa giorni con_veto senza_veto delta_CAGR CAGR_senza'.split())
    print(a.sum(numeric_only=True),a.errore_max.max())
    if not sys.argv[1:]:
        a.to_csv(out.parent/'verifica.csv',index=False)
        b.to_csv(out.parent/'omissioni.csv',index=False)
