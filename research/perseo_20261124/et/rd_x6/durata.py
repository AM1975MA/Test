from nullo_b import *
assert (P6/'nullb.ok').exists()
import warnings
warnings.filterwarnings('ignore',message='Mean of empty slice')
summ=[];phase=[];years=[];band=[]
for m in ('TR','USA','EU'):
    d=loadarea(m)
    a=pd.read_parquet(Q/f'{m}_x5.parquet').query('puro')
    cols,j=np.unique(a.j,return_inverse=True)
    t=a.t.to_numpy()-a.t.min();ti=np.arange(a.t.min(),a.t.max()+1);dates=d['days'][ti]
    c=d['c'][:,cols];div=d['div'][:,cols];cash=div.cumsum(0)
    yday=ratio(c+div,sposta(c,1))
    g=score(np.sign(yday)).shift(21).rolling(231).mean().to_numpy()[ti]
    fresh=ratio(c[ti-21]+cash[ti-21]-cash[ti-252],c[ti-252])
    np.testing.assert_allclose(fresh[a.stima-a.t.min(),j],a.annuo,rtol=1.e-10,atol=1.e-11)
    def grid0(x,fill=np.nan):
        mat=np.full((len(dates),len(cols)),fill);mat[t,j]=x;return mat
    vol=grid0(a.vol);beta=grid0(a.beta)
    time={};stats={}
    for h in (5,21):
        u=pd.read_parquet(Q6/f'{m}_{h}.parquet')
        for k in ['j','data']:np.testing.assert_array_equal(u[k],a[k])
        v=grid0(u.valido,False);hi=grid0(u.alto,False)
        y=grid0(u.y);old=grid0(u.anno)
        assert not (hi&~v).any()
        np.testing.assert_allclose(g[np.isfinite(g)&hi],grid0(u.continuita)[np.isfinite(g)&hi],atol=1e-10)
        z,w=compare(y,hi,v,old,fresh,g,vol,beta)
        z.index=dates
        # Verifica indipendente con minimi quadrati su un campione di date equispaziate.
        ids=np.flatnonzero(z.parziale.notna())
        if len(ids):
            from scipy.stats import rankdata
            for i in np.unique(ids[np.linspace(0,len(ids)-1,15).astype(int)]):
                mat=rankdata(np.stack([v0[i,w[i]] for v0 in [fresh,vol,beta,g,y]],axis=1),axis=0)
                x=np.column_stack([np.ones(len(mat)),mat[:,:3]])
                residual=mat[:,3:]-x@np.linalg.lstsq(x,mat[:,3:],rcond=None)[0]
                np.testing.assert_allclose(np.corrcoef(residual.T)[0,1],z.parziale.iloc[i],atol=1.e-9)
        def record(b):
            return dict(area=m,H=h,date=b.delta.count(),date_parziali=b.parziale.count(),**b.mean().to_dict())
        orig=pd.read_parquet(Q6/f'{m}_giorni.parquet')[h]['continuita']['IC'].count()
        summ.append(dict(**record(z),date_X6=orig,perse=orig-z.delta.count()))
        for off in range(h):phase.append(dict(fase=off,**record(z.iloc[off::h])))
        for year,b in z.groupby(z.index.year):
            if b.delta.count():years.append(dict(anno=year,**record(b)))
        snap=u[['data','j','alto','valido']].copy()
        for k,x in dict(comune=w,freq=g,mom=fresh,beta=beta,vol=vol).items():snap[k]=x[t,j]
        snap.to_parquet(Q6/f'{m}_{h}_b.parquet',index=False,compression='zstd')
        time[h]=z
        for k in ['delta','parziale','calendario','continuita','aggiornato','mensile']:
            if z[k].count()>=126:stats[(h,k)]=z[k]
    pd.concat(time,axis=1).to_parquet(Q6/f'{m}_giorni_b.parquet')
    # Preserva i vuoti temporali interni per il ricampionamento.
    d0=pd.DataFrame(stats);d0=d0.loc[d0.first_valid_index():d0.last_valid_index()]
    for block in (42,126):
        mu,se,l,u=boot(d0.to_numpy(),block=block)
        for i,(h,k) in enumerate(stats):
            band.append(dict(area=m,H=h,misura=k,blocco=block,n=d0[(h,k)].count(),
                             media=mu[i],se=se[i],t=mu[i]/se[i],inf=l[i],sup=u[i]))
for z,filename in [(summ,'continuita'),(phase,'fasi_b'),(years,'anni_b'),(band,'bande_b')]:save6(z,filename)
r=pd.DataFrame(band).query("misura in ['delta','parziale']")
save6([dict(H=h,stimate=len(q),richieste=12,sopra_zero=int((q.inf>0).sum()),passa=len(q)==12 and (q.inf>0).all())
       for h,q in r.groupby('H')],'criteri_b')
print(pd.DataFrame(summ).round(5).to_string(index=False))
