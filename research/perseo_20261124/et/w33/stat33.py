"""Intervalli appaiati per Calmar e Sortino. I blocchi ricostruiscono i drawdown alle aperture."""
from confronto import *
def pezzo(path):
    x=np.log(path/path[...,:1]);r=path[...,1:]/path[...,:-1]-1
    return np.stack((x[...,-1],x.min(-1),x.max(-1),(x-np.maximum.accumulate(x,-1)).min(-1),r.sum(-1),
          (np.minimum(0.,r)**2).sum(-1),np.full(r.shape[:-1],r.shape[-1])),axis=-1)
def join(x,y):
    a,b,c,d,e,f,g=np.moveaxis(x,-1,0);h,i,j,k,l,m,n=np.moveaxis(y,-1,0)
    return np.stack((a+h,np.minimum(b,a+i),np.maximum(c,a+j),np.minimum(np.minimum(d,k),a+i-c),e+l,f+m,g+n),axis=-1)
def stati(x,anni):
    return np.stack((np.expm1(x[...,0]/anni)/np.maximum(-np.expm1(x[...,3]),1.e-12),
                     x[...,4]*np.sqrt(252)/np.sqrt(np.maximum(1.e-12,x[...,5]*x[...,6]))),axis=-1)
def compute(job):
    m,L=job;arrays=[]
    pairs=confronti if L==6 else [('SCUDO','BP')]
    keys=nomi if L==6 else ['BP','SCUDO']
    for g in gruppi:
        with np.load(q/f'run_{g}_{m}.npz') as a,np.load(q/f'b_{g}_{m}.npz') as b:
            mo=a['mo'];d=pd.DatetimeIndex(a['dates'])
            v=np.concatenate([a['v0'],b['v0']]) if L==6 else a['v0'][[0,nomi.index('SCUDO')]]
            arrays.append(v)
    v=np.stack(arrays,axis=1)
    anni=(d[-1]-d[0]).days/365.2425
    def confronto(y):
        delta=y[...,[keys.index(k) for k,r in pairs],:,:]-y[...,[keys.index(r) for k,r in pairs],:,:]
        return np.stack((delta[...,0,:],np.median(delta[...,1:,:],axis=-2)),axis=-2)
    actual=confronto(stati(pezzo(v),anni))
    single=np.stack([pezzo(v[...,i:j+1]) for i,j in zip(mo,mo[1:])])
    batches={1:single}
    for size in range(2,L+1):
        batches[size]=join(batches[size-1],np.roll(single,1-size,axis=0))
    def assemble(ix):
        res=batches[L][ix[:,0]]
        for k in range(1,ix.shape[1]):res=join(res,batches[min(L,82-k*L)][ix[:,k]])
        return res
    draws=np.random.default_rng(20261228+L).integers(0,82,size=(10000,(82+L-1)//L))
    np.testing.assert_allclose(assemble(np.arange(0,82,L)[None,:])[0],pezzo(v),atol=1.e-12)
    for ix in draws[:2]:
        months=(ix[:,None]+np.arange(L)).ravel()[:82]%82
        idx=np.concatenate([np.arange(mo[j],mo[j+1]) for j in months])
        lr=np.diff(np.log(v),axis=-1)[...,idx]
        fake=np.exp(np.concatenate([np.zeros_like(lr[...,:1]),lr],axis=-1).cumsum(-1))
        np.testing.assert_allclose(assemble(ix[None,:])[0],pezzo(fake),atol=1.e-11)
    bs=np.concatenate([confronto(stati(assemble(b),anni)) for b in np.array_split(draws,200)])
    sd=bs.std(0,ddof=1);z=np.abs(bs-actual)/np.where(sd>1.e-9,sd,np.inf)
    return actual,sd,z.reshape(len(draws),-1).max(1),np.quantile(bs,[.025,.975],axis=0)
if __name__=='__main__':
    rows=[]
    with mp.get_context('fork').Pool(3) as pool:
        for L in [6,3,12]:
            pairs=confronti if L==6 else [('SCUDO','BP')]
            result=pool.map(compute,[(m,L) for m in aree])
            critical=np.quantile(np.maximum.reduce([r[2] for r in result]),.95)
            print('Mesi',L,'Famiglia',3*4*len(pairs),'repliche',10000,'critico',critical,flush=True)
            for m,(act,sd,z,pct) in zip(aree,result):
                for (i,j,k),v in np.ndenumerate(act):
                    radius=critical*sd[i,j,k]
                    rows.append([m,L,*pairs[i],['catalogo','panieri'][j],['Calmar','Sortino'][k],v,sd[i,j,k],v-radius,v+radius,*pct[:,i,j,k]])
    intv=pd.DataFrame(rows,columns='area mesi metodo base ambito metrica scarto sd sim_inf sim_sup sing_inf sing_sup'.split())
    save('intervalli',intv)
    df=pd.read_csv(p/'cataloghi.csv').query("periodo=='intero'")
    agg=pd.read_csv(p/'panieri.csv').query("periodo=='intero' and scenario=='vigilia'")
    res=[]
    for k in nomi[1:]:
        v=intv.query("metodo==@k and base=='BP' and mesi==6")
        c=v.query("ambito=='catalogo'").pivot(index='area',columns='metrica',values='scarto')
        u=v.query("ambito=='panieri'").pivot(index='area',columns='metrica',values='scarto')
        for x,y in [(c,df.query("metodo==@k and scenario=='vigilia'")),(u,agg.query('metodo==@k'))]:
            for name in ['Calmar','Sortino']:
                np.testing.assert_allclose(x[name],y.set_index('area')['d'+name].sort_index(),atol=1.e-8)
        s=df.query("metodo==@k and scenario!='vigilia'").groupby('scenario').dCalmar.median()
        strict=min(c.Calmar.min(),u.Calmar.min())>1.e-9
        so=u.Sortino.min()>=-1.e-9
        stress=s.min()>1.e-9
        passed=v.query("metrica=='Calmar'").sim_inf.min()>0
        res.append([k,'W33B' if k in extra else 'W32' if k in controlli else 'W33',c.Calmar.min(),u.Calmar.min(),u.Sortino.min(),s.min(),strict,so,stress,strict and so and stress,passed,strict and so and stress and passed])
    verdict=pd.DataFrame(res,columns='metodo ramo minCalmar medCalmar medSortino stressCalmar calmar sortino stress robusto IC confermato'.split())
    save('verdetto',verdict)
    print(verdict.iloc[:,6:].sum())
