from direzione import *
import warnings
warnings.filterwarnings('ignore',message='Mean of empty slice')
assert (P6/'null.ok').exists()
from dati import bench,flagship

def pairs(x,y,mask,high):
    # Calcola solo le coppie della stessa data. Le parità valgono mezzo punto.
    n=mask.sum(1)
    size=int(n.max())
    ix=np.argsort(~mask,axis=1,kind='stable')[:,:size]
    i,j=np.triu_indices(size,1)
    total=np.full(len(n),np.nan);sel=total.copy()
    for k in range(0,len(n),96):
        s=slice(k,k+96)
        a,b,v,g=[np.take_along_axis(u[s],ix[s],axis=1) for u in (x,y,mask,high)]
        score=(1+np.sign(a[:,i]-a[:,j])*np.sign(b[:,i]-b[:,j]))/2
        total[s]=mean(score,v[:,i]&v[:,j])
        sel[s]=mean(score,g[:,i]&g[:,j])
    return total,sel

def measure(x,y,ya,v,hi,anno):
    allg,g=gruppi(v,hi,x,y)
    outer=allg&~g
    whole=corr(x,y,allg);top=corr(x,y,g,2)
    baseline=corr(anno,y,g,2)
    p,p1=pairs(x,y,allg,g)
    # Le quattro differenze impiegano esclusivamente giornate abbinate.
    z=pd.DataFrame(dict(IC=top,universo=whole,resto=corr(x,y,outer,2),
                       anno=baseline,delta=top-whole,delta_anno=top-baseline,
                       coppie=p1,coppie_tutte=p,delta_coppie=p1-p,
                       depurato=corr(x,ya,g,2),n=g.sum(1)))
    return z.where(pd.Series(np.isfinite(top)&np.isfinite(whole)&np.isfinite(baseline)),axis=0)

def stats(z):
    w=z.dropna(subset=['IC'])
    if len(w)<2:return dict(date=len(w))
    return dict(date=len(w),da=w.index[0].date(),fine=w.index[-1].date(),
        mediana=w.n.median(),ICIR=w.IC.mean()/w.IC.std(),hit=(w.IC>0).mean(),
        **w.drop(columns='n').mean().to_dict())

def build(m):
    d=loadarea(m)
    e=loadarea('EU' if m=='USA' else 'USA')
    idx=d['days']
    a=pd.read_parquet(Q/f'{m}_x5.parquet').query('puro').copy()
    assert a.adv.min()>=1.e6 and (a.stima<=a.t).all() and not a.duplicated(['t','j']).any()
    assert (idx[a.t]==a.data).all()
    jt,j=np.unique(a.j,return_inverse=True)
    t0=a.t.min();t=a.t.to_numpy()-t0
    dates=idx[t0:a.t.max()+1];ti=np.arange(t0,a.t.max()+1)
    def grid0(x):
        mat=np.full((len(dates),len(jt)),np.nan);mat[t,j]=x;return mat
    ul=d['ul']
    o,c,div,vol=[d[z][:,jt] for z in ('o','c','div','v')]
    turn=np.where(vol>0,c*vol,0.)
    adv=pd.DataFrame(turn).rolling(21).mean().to_numpy()
    np.testing.assert_allclose(adv[a.t,j],a.adv,rtol=1.e-10)
    r=ratio(c+div,sposta(c,1))
    # Nessuna anticipazione della barra statunitense in Europa.
    diff=bench(e,idx)[:,1:]
    lag=sposta(diff,1)
    assert np.all(idx[1:]>idx[:-1])
    local=locali(r,turn);f=estero(r,lag)
    for cut in np.quantile(ti,[.25,.5,.75]).astype(int):
        for short,long in zip(locali(r[:cut+1],turn[:cut+1]),local):
            np.testing.assert_allclose(short[-1],long[cut],atol=1e-10,equal_nan=True)
        np.testing.assert_allclose(estero(r[:cut+1],lag[:cut+1])[-1],f[cut],atol=1e-10,equal_nan=True)
    local=[z[ti] for z in local];f=f[ti]
    annual=grid0(a.annuo);long=grid0(a.lungo);beta=grid0(a.beta)
    flag=grid0(a.comune.astype(int))==1
    # Verifica indipendente delle correlazioni su prefissi nei giorni selezionati.
    for cut in np.quantile(ti,[.25,.5,.75]).astype(int):
        ids=np.flatnonzero(np.isfinite(annual[cut-t0]))
        if len(ids)>1:
            w=r[cut-62:cut+1,ids]
            assert np.isfinite(w).all() and np.triu(np.corrcoef(w.T),1).max()<=.98+1.e-12
            assert ul.gruppo17.to_numpy()[jt[ids]].size==len(np.unique(ul.gruppo17.to_numpy()[jt[ids]]))
    benchj=ul.symbol.tolist().index('SPY' if m=='USA' else 'EXSA.DE')
    cash=div.cumsum(0);refcash=d['div'][:,benchj].cumsum()
    frames={};health=[]
    for h in (5,21):
        p=pd.read_parquet(Q/f'{m}_prob_{h}.parquet')
        for k in ['t','j','data']:np.testing.assert_array_equal(p[k],a[k])
        up,down=(grid0(p[u+'_completo']) for u in ('primo','ultimo'))
        v,hi,dct=prepara(up,down,annual,long,local,f)
        y=grid0(a['y'+str(h)])
        # Ricostruzione delle etichette con accessi diretti agli indici.
        last=a.t.to_numpy()+1+h
        start=last-h
        valid=last<len(idx)
        st,en,jj=start[valid],last[valid],j[valid]
        obs=ratio(o[en,jj]+(cash[en,jj]-cash[st,jj]),o[st,jj])
        np.testing.assert_allclose(obs,a['y'+str(h)].to_numpy()[valid],atol=1.e-11,equal_nan=True)
        yt=ti+1+h;ok=yt<len(idx)
        assert not np.isfinite(y[~ok]).any()
        ref=np.full(len(ti),np.nan);ro=d['o'][:,benchj];st=ti[ok]+1
        ref[ok]=ratio(ro[yt[ok]]+refcash[yt[ok]]-refcash[st],ro[st])
        ya=y-ref[:,None]*beta
        # Verifica diretta del modello completo e dell'embargo sul primo tratto.
        vv=np.isfinite(annual)
        xt=features(*[(2*pct(z,vv)-1)[t,j] for z in [grid0(a.vol),beta,annual,long]])
        mo=np.flatnonzero(~dates.to_period('M').duplicated())
        cut=mo[-6];keep=t<cut
        ysub=y[:cut].copy();ysub[-h-1:]=np.nan
        ok0=np.isfinite(ysub);ok0&=(ok0.sum(1)>=10)[:,None]
        lab=labels(ysub,ok0)[t[keep],j[keep]]
        test,logs=predict(xt[keep],lab,t[keep],mo[mo<cut],h,True)
        np.testing.assert_allclose(test[:,0,:2],np.stack([down,up],axis=-1)[t[keep],j[keep]],atol=1.e-9,equal_nan=True)
        assert min(u['separazione'] for u in logs)>=21
        missing=ok&(~np.isfinite(y)&v).any(1)
        health.append(dict(area=m,H=h,inizio=dates[v.any(1)][0].date(),date_mature=(v.any(1)&ok).sum(),
          scartate=missing.sum(),incomplete=(v&~np.isfinite(y)&ok[:,None]).sum(),righe=(v&ok[:,None]).sum(),
          titoli=len(jt),mediana=np.median(v.sum(1)[v.any(1)]),alto=np.median(hi.sum(1)[v.any(1)]),
          previsioni_ricontrollate=np.isfinite(test[:,0,0]).sum(),prefissi=3,adv_min=a.adv.min()))
        snap=a[['data','j','adv','stima','comune']].copy()
        for k,z in dict(**dct,p=up+down,alto=hi,valido=v,y=y,residuo=ya).items():snap[k]=z[t,j]
        snap.to_parquet(Q6/f'{m}_{h}.parquet',index=False,compression='zstd')
        frames[h]=(v,hi,dct,y,ya,flag,up+down)
    return dates,frames,health

def run(m):
    dates,frames,health=build(m)
    print(health,flush=True)
    b={};series={};rows=[];years=[];phases=[];extras=[];bands=[]
    for h,(v,hi,dct,y,ya,flag,ps) in frames.items():
        for key,x in dct.items():
            who=dict(area=m,H=h,segnale=key)
            z=measure(x,y,ya,v,hi,dct['anno']);z.index=dates
            rows.append(dict(**who,**stats(z)))
            for year,part in z.groupby(dates.year):
                if part.IC.count()>1:years.append(dict(**who,anno_sol=year,**stats(part)))
            for phase in range(h):phases.append(dict(**who,fase=phase,**stats(z.iloc[phase::h])))
            extras.append(dict(**who,verifica='dal_2024_03',**stats(z.loc['2024-03-01':])))
            if m=='TR':
                w=v&~flag
                otherhi=code(ps,w)[2]
                z2=measure(x,y,ya,w,otherhi,dct['anno']);z2.index=dates
                extras.append(dict(**who,verifica='TR_senza_ISIN_EU',**stats(z2)))
            series[(h,key)]=z
            for metric in ['IC','delta','delta_anno','delta_coppie']:
                if z[metric].count()>1:b[(h,key,metric)]=z[metric]
    x=pd.DataFrame(b).dropna(how='all')
    assert len(b)==2*len(names)*4
    for size in (42,126):
        mu,se,lo,up=boot(x.to_numpy(),block=size)
        for i,(h,key,metric) in enumerate(b):
            bands.append(dict(area=m,H=h,segnale=key,metrica=metric,blocco=size,
                         media=mu[i],se=se[i],t=mu[i]/se[i] if se[i]>1e-14 else np.nan,inf=lo[i],sup=up[i]))
    pd.concat(series,axis=1).to_parquet(Q6/f'{m}_giorni.parquet')
    return [rows,bands,years,phases,extras,health]

if __name__=='__main__':
    allrows=[[] for _ in range(6)]
    for m in ['TR','USA','EU']:
        out=run(m)
        for a,b,k in zip(allrows,out,['segnali','bande','anni','fasi','sensibilita','igiene']):
            a.extend(b);save6(a,k)
        print(m,'ok',flush=True)
    b=pd.DataFrame(allrows[1]);status=[]
    for (h,key),a in b.groupby(['H','segnale']):
        assert len(a)==24
        status.append(dict(H=h,segnale=key,IC_t2=int((a.query("metrica=='IC'").t>2).sum()),
            soglie_superate=int((a.inf>0).sum()),richieste=len(a),passa=bool((a.inf>0).all() and (a.query("metrica=='IC'").t>2).all())))
    save6(status,'criteri')
