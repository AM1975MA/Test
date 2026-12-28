"""Intervalli appaiati per Calmar e Sortino. I blocchi ricostruiscono i drawdown alle aperture."""
import numpy as np,pandas as pd,multiprocessing as mp
from pathlib import Path
p=Path(__file__).resolve().parent
q=p/'privato'
aree=['TR','USA','EU']
gruppi=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
confronti=[('RELATIVA','BP'),('SOLO_E','BP'),('QUALITA','BP'),('SOLO_E','RELATIVA'),('QUALITA','RELATIVA'),('QUALITA','SOLO_E'),('B_ZERO','QUALITA'),('C_GIORNO','RELATIVA'),('C_GIORNO_R','C_BASE_R'),('LIBERA','BP'),('attiva_1','attiva_0')]
confronti+=[(k+'_'+t,'COPPIA_'+t) for k in ('SOLO1','SOLO2','TUTTO1','TUTTO2','PARI') for t in ('F','R')]
confronti+=[(k+'_1',k+'_0') for k in ('rango','esposizione','stop','rientro','attesa','errore','calibra','ingresso')]
nomi=list(dict.fromkeys([a for pair in confronti for a in pair]))
def save(tag,df):df.to_csv(p/(tag+'.csv'),index=False,float_format='%.11g')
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
    pairs=confronti
    keys=nomi
    for g in gruppi:
        with np.load(q/f'dati_{g}_{m}.npz') as a:
            mo=a['mo'];d=pd.DatetimeIndex(a['days'])
            v=a['operativi'][[list(a['nomi_operativi']).index(k) for k in keys]]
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
    draws=np.random.default_rng(20261228+L).integers(0,82,size=(4999,(82+L-1)//L))
    np.testing.assert_allclose(assemble(np.arange(0,82,L)[None,:])[0],pezzo(v),atol=1.e-12)
    for ix in draws[:2]:
        months=(ix[:,None]+np.arange(L)).ravel()[:82]%82
        idx=np.concatenate([np.arange(mo[j],mo[j+1]) for j in months])
        lr=np.diff(np.log(v),axis=-1)[...,idx]
        fake=np.exp(np.concatenate([np.zeros_like(lr[...,:1]),lr],axis=-1).cumsum(-1))
        np.testing.assert_allclose(assemble(ix[None,:])[0],pezzo(fake),atol=1.e-11)
    bs=np.concatenate([confronto(stati(assemble(b),anni)) for b in np.array_split(draws,125)])
    sd=bs.std(0,ddof=1);z=np.abs(bs-actual)/np.where(sd>1.e-9,sd,np.inf)
    return actual,sd,z.reshape(len(draws),-1).max(1),np.quantile(bs,[.025,.975],axis=0)
if __name__=='__main__':
    rows=[]
    with mp.get_context('fork').Pool(min(3,int(__import__("os").getenv("JOBS","3")))) as pool:
        for L in [6]:
            pairs=confronti
            result=pool.map(compute,[(m,L) for m in aree])
            critical=np.quantile(np.maximum.reduce([r[2] for r in result]),.95)
            print('Mesi',L,'Famiglia',3*4*len(pairs),'repliche',4999,'critico',critical,flush=True)
            for m,(act,sd,z,pct) in zip(aree,result):
                for (i,j,k),v in np.ndenumerate(act):
                    radius=critical*sd[i,j,k]
                    rows.append([m,L,*pairs[i],['catalogo','panieri'][j],['Calmar','Sortino'][k],v,sd[i,j,k],v-radius,v+radius,*pct[:,i,j,k]])
    intv=pd.DataFrame(rows,columns='area mesi metodo base ambito metrica scarto sd sim_inf sim_sup sing_inf sing_sup'.split())
    save('intervalli',intv)
