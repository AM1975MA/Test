"""Eventi di cambio. Sono osservazioni appaiate a titolare comune, senza capitalizzazione."""
from analisi import *
from dati import data
def compare(m,g,d,e,f,div):
    X=d['X'];hh=d['h'];k=d['K']
    p=d['pred0'];j=np.arange(len(hh))
    valid=np.arange(12)[None,:]<k[:,None]
    def best(x):return np.where(valid,x,-np.inf).argmax(1)
    mom=best(X[:,:,3])
    reps=X[:,:,31].astype(int)
    # Posizione precedente dalla mappa completa dei membri, anche dopo cambio rappresentante.
    old=np.roll(reps[j,mom],1)
    # Carta delle famiglie anche per le metà, ricostruita se non salvata.
    with np.load(P/(m+'_'+g+'_links.npz')) as w:lab=w['labels']
    prev=lab[j,f[old]];use=d['use0']&(hh+7<len(e['days']))
    replace=(prev<0)|(np.roll(k,1)==0)
    old=np.where(replace,reps[j,mom],old)
    prev=np.where(replace,mom,prev)
    assert (prev[use]>=0).all()
    # Se una classe del titolare precedente non ha più un prezzo noto, usare il ripiego.
    missing=~e['ok'][hh-1,old]
    old=np.where(missing,reps[j,mom],old);prev=np.where(missing,mom,prev);replace|=missing
    ahead=((X[:,:,3]>X[j,prev,3,None])&valid).sum(1)
    keep=ahead<(k+2)//3
    group=np.stack([prev,best(-X[:,:,8]),best(-X[:,:,4]),np.where(keep,prev,mom),
                    best(p[:,:,0]),best(p[:,:,1])],1)
    buy=np.where(group==prev[:,None],old[:,None],reps[j[:,None],group])
    names0=['H','C','V','M','B','G']
    periods=parts(m,d)
    u=j[use];t=hh[use];a=old[u,None];b=buy[u]
    op=e['op'];ok=e['ok'];med=e['med'];vol=e['vol'];pc=e['pc']
    P0=op[t[:,None]-1,a];P1=op[t[:,None]-1,b];units=np.floor(9500/P0)
    want=(a!=b)&(units>0)
    for sc in ['c1','c2','s1','s2']:
        rate,cap=(.0015,.1) if sc[0]=='c' else (.003,.01)
        t0=t[:,None]+int(sc[1]);t1=t0+5
        sell=op[t0,a];new=op[t0,b]
        v0=op[t1,a]+div[t1,a]-div[t0,a]
        v1=op[t1,b]+div[t1,b]-div[t0,b]
        count=np.maximum(0,np.floor((units*P0*(1-rate)-2)/(P1*1.02*(1+rate))))
        # Importi monetari e pb coincidono su un capitale convenzionale di 10.000.
        paid=2+rate*(sell*units+new*count)
        good=ok[t0,a]&ok[t0,b]&(new<=1.02*pc[t0,b])&(count>0)&(units*sell>=count*new+paid)
        good&=(units<=np.minimum(vol[t0,a],med[t0,a])*cap)&(count<=np.minimum(vol[t0,b],med[t0,b])*cap)
        missing=~(ok[t1,a]&ok[t1,b])
        trade=want&good&~missing
        pnl=np.where(trade,count*(v1-new)-units*(v0-sell)-paid,0.)
        costs=np.where(trade,paid,0.)
        assert np.isfinite(pnl).all() and (pnl[:,0]==0).all()
        for period,mask in periods.items():
            if g!='FULL' and period not in ['intero','2022-24']:continue
            r=mask[u]
            if not r.any():continue
            for q,name in enumerate(names0):
                p0=pnl[r,q];p1=pnl[r,5]-p0;active=trade[r,q]
                yield dict(area=m,gruppo=g,scenario=sc,periodo=period,metodo=name,n=r.sum(),ripieghi=replace[u[r]].sum(),
                    proposte=want[r,q].sum(),cambi=active.sum(),valutazione_assente=(want&good&missing)[r,q].sum(),
                    lordo=(p0+costs[r,q]).mean(),costi=costs[r,q].mean(),netto=p0.mean(),mediana=np.median(p0),
                    netto_per_cambio=p0[active].mean() if active.any() else np.nan,
                    G_meno_metodo=p1.mean(),G_vince=(p1>1e-10).sum(),G_perde=(p1< -1e-10).sum(),
                    G_senza3=np.sort(p1)[:-3].mean() if len(p1)>3 else np.nan)
        if g=='FULL':np.savez(P/(m+'_'+sc+'_pnl.npz'),pnl=pnl,trade=trade,costs=costs,t=t)
def F26(m,d,e,f):
    # Rami autonomi già calcolati a 21 aperture. Nessun nuovo ordine.
    with np.load(P/(m+'_mappa.npz')) as z:lab=z['labels']
    with np.load('sim26/'+m+'/FULL_conti.npz') as z:hs=z['h'];y=z['y']
    tbl=pd.read_csv('sim26/'+m+'/FULL_scelte.csv')
    tbl=tbl[(tbl.osservatore=='c1')&(tbl.proposto!=tbl.scelto)]
    tr=[]
    for h,v in zip(hs,y):
        t=np.searchsorted(d['h'],h,side='right')-1
        if t<0 or not d['use2'][t] or not np.isfinite(v[[0,2]]).all():continue
        row=tbl[tbl.h==h]
        if len(row)==0:continue
        a,b=[lab[t,f[row[key].to_numpy(int)]] for key in ['proposto','scelto']]
        if min(a.min(),b.min())<0:continue
        dis=d['pred2'][t,b]-d['pred2'][t,a]
        tr.append([h,*dis.mean(0),10000*v[0],10000*v[2]])
    for q,name in enumerate(['B','G'],1):
        for lag in (1,2):
            for st in [-1,0,1]:
                a=np.array([row[lag+2] for row in tr if np.sign(row[q])==st])
                yield dict(area=m,stima=name,ritardo=lag,esito_stima=st,origini=len(hs),coperte=len(tr),n=len(a),
                    media_pb=a.mean() if len(a) else np.nan,mediana_pb=np.median(a) if len(a) else np.nan,positive=(a>0).sum())
if __name__=='__main__':
    ris=[];r26=[]
    for m in ['TR','USA','EU']:
        e,f,t=data(m);div=e['div'].cumsum(0)
        for g in groups:
            d=read(m,g)
            ris.extend(compare(m,g,d,e,f,div))
            if g=='FULL':r26.extend(F26(m,d,e,f))
        print(m,len(ris),flush=True)
    save(ris,'cambi');save(r26,'rami')
