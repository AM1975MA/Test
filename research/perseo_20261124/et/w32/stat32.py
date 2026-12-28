"""Intervalli simultanei appaiati per le due famiglie e i riferimenti senza liquidità."""
from lettura32 import *
def pezzo(path):
    x=np.log(path/path[...,:1])
    return np.stack((x[...,-1],x.min(-1),x.max(-1),(x-np.maximum.accumulate(x,-1)).min(-1)),axis=-1)
def join(x,y):
    # Identità per giunzione di due tratti logaritmici.
    a,b,c,d=np.moveaxis(x,-1,0);e,f,g,h=np.moveaxis(y,-1,0)
    return np.stack((a+e,np.minimum(b,a+f),np.maximum(c,a+g),np.minimum(np.minimum(d,h),a+f-c)),axis=-1)
def stati(x,anni):
    return 100*np.stack((np.expm1(x[...,0]/anni),np.expm1(x[...,3])),axis=-1)
def confronto(y):
    delta=y[...,[metodi.index(k) for k,r in confronti],:,:]-y[...,[metodi.index(r) for k,r in confronti],:,:]
    return np.stack((delta[...,0,:],np.median(delta[...,1:,:],axis=-2)),axis=-2)
def esegui(m):
    arrays=[]
    for g in gruppi:
        with np.load(q/f'run_{g}_{m}.npz') as a,np.load(q/f'b_{g}_{m}.npz') as b:
            mo=a['mo'];d=pd.DatetimeIndex(a['dates'])
            arrays.append(np.concatenate([a['v0'],b['v0']]))
    v=np.stack(arrays,axis=1)
    anni=(d[-1]-d[0]).days/365.2425
    actual=confronto(stati(pezzo(v),anni))
    single=np.stack([pezzo(v[...,i:j+1]) for i,j in zip(mo,mo[1:])])
    batches={1:single}
    for size in range(2,7):
        batches[size]=join(batches[size-1],np.roll(single,1-size,axis=0))
    def assemble(ix):
        res=batches[6][ix[:,0]]
        for k in range(1,14):res=join(res,batches[6 if k<13 else 4][ix[:,k]])
        return res
    np.testing.assert_allclose(assemble(np.arange(0,82,6)[None,:])[0],pezzo(v),atol=1.e-12)
    for ix in draws[:2]:
        months=(ix[:,None]+np.arange(6)).ravel()[:82]%82
        idx=np.concatenate([np.arange(mo[j],mo[j+1]) for j in months])
        lr=np.diff(np.log(v),axis=-1)[...,idx]
        fake=np.exp(np.concatenate([np.zeros_like(lr[...,:1]),lr],axis=-1).cumsum(-1))
        np.testing.assert_allclose(assemble(ix[None,:])[0],pezzo(fake),atol=1.e-12)
    bs=np.concatenate([confronto(stati(assemble(b),anni)) for b in np.array_split(draws,200)])
    sd=bs.std(0,ddof=1);z=np.abs(bs-actual)/np.where(sd>1.e-9,sd,np.inf)
    return actual,sd,z.reshape(len(draws),-1).max(1),np.quantile(bs,[.025,.975],axis=0)
if __name__=='__main__':
    draws=np.random.default_rng(20261228).integers(0,82,size=(10000,14))
    with mp.get_context('fork').Pool(3) as pool:result=pool.map(esegui,aree)
    critical=np.quantile(np.maximum.reduce([r[2] for r in result]),.95)
    print('Famiglia',3*4*len(confronti),'repliche',len(draws),'critico',critical)
    rows=[]
    for m,(act,sd,z,pct) in zip(aree,result):
        for (i,j,k),v in np.ndenumerate(act):
            radius=critical*sd[i,j,k]
            rows.append([m,*confronti[i],['catalogo','panieri'][j],['CAGR','maxDD'][k],v,sd[i,j,k],v-radius,v+radius,*pct[:,i,j,k]])
    intv=pd.DataFrame(rows,columns='area metodo base ambito metrica scarto sd sim_inf sim_sup sing_inf sing_sup'.split())
    save('intervalli',intv)
    df=pd.read_csv(p/'cataloghi.csv').query("periodo=='intero'")
    agg=pd.read_csv(p/'panieri.csv').query("periodo=='intero' and scenario=='vigilia'")
    res=[]
    for k,b in confronti:
        v=intv.query("metodo==@k and base==@b")
        c=v.query("ambito=='catalogo'").pivot(index='area',columns='metrica',values='scarto').reset_index()
        u=v.query("ambito=='panieri'").pivot(index='area',columns='metrica',values='scarto').reset_index()
        def extra(t):return df.query("metodo==@t and scenario!='vigilia'").set_index(['area','scenario'])[['CAGR','maxDD']]
        s=extra(k)-extra(b)
        g,r='CAGR','maxDD'
        strict=min(c[g].min(),u[g].min())>=-1.e-8 and min(c[r].min(),u[r].min())>1.e-8
        relax=min(c[g].min(),u[g].min())>=-1 and min(c[r].min(),u[r].min())>1.e-8 and u[u.area=='EU'][g].iloc[0]>=-1.e-8
        stress=min(s[g].min(),s[r].min())>=-1
        passed=v.query("metrica=='maxDD'").sim_inf.min()>0 and v.sim_sup.min()>=0
        res.append([k,b,c[g].min(),c[r].min(),u[g].min(),u[r].min(),s[g].min(),s[r].min(),strict,relax,stress,passed,strict and stress and passed])
    verdict=pd.DataFrame(res,columns='metodo base minCAGR minDD medCAGR medDD stressCAGR stressDD stretto tolleranza stress IC promosso'.split())
    save('verdetto',verdict)
    print(verdict.iloc[:,8:].sum())
