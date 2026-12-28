"""Blocchi circolari di mesi. Mantiene i rendimenti giornalieri e la dipendenza fra conti."""
from risultati30 import *
def pezzo(path):
    x=np.log(path/path[...,:1])
    return np.stack((x[...,-1],x.min(-1),x.max(-1),(x-np.maximum.accumulate(x,-1)).min(-1)),axis=-1)
def unisci_blocchi(x,y):
    # Segmento (chiusura log, minimo log, massimo log, maxDD log) con valore iniziale 0.
    a,b,c,d=np.moveaxis(x,-1,0);e,f,g,h=np.moveaxis(y,-1,0)
    return np.stack((a+e,np.minimum(b,a+f),np.maximum(c,a+g),np.minimum(np.minimum(d,h),a+f-c)),axis=-1)
def stati(x,anni):
    return 100*np.stack((np.expm1(x[...,0]/anni),np.expm1(x[...,3])),axis=-1)
def confronto(y):
    delta=y[...,1:,:,:]-y[...,0:1,:,:]
    return np.stack((delta[...,0,:],np.median(delta[...,1:,:],axis=-2)),axis=-2)
def esegui(m,draws):
    d,mo=read('FULL',m)
    arrays=[]
    for g in groups:
        with np.load(q/f'run_{g}_{m}.npz') as a,np.load(q/f'b_{g}_{m}.npz') as b:
            arrays.append(unisci(a['v'][:,0],b['v'][:,0]))
    v=np.stack(arrays,axis=1)
    anni=(d[-1]-d[0]).days/365.2425
    actual=confronto(stati(pezzo(v),anni))
    single=np.stack([pezzo(v[...,i:j+1]) for i,j in zip(mo,mo[1:])])
    batches={1:single}
    for size in range(2,7):
        batches[size]=unisci_blocchi(batches[size-1],np.roll(single,1-size,axis=0))
    def assemble(ix):
        res=batches[6][ix[:,0]]
        for k in range(1,6):res=unisci_blocchi(res,batches[6 if k<5 else 4][ix[:,k]])
        return res
    np.testing.assert_allclose(assemble(np.array([[0,6,12,18,24,30]]))[0],pezzo(v),atol=1.e-12)
    # Ricontrollo diretto con nuove giunzioni comprese quelle circolari.
    for ix in draws[:2]:
        months=(ix[:,None]+np.arange(6)).ravel()[:34]%34
        idx=np.concatenate([np.arange(mo[j],mo[j+1]) for j in months])
        lr=np.diff(np.log(v),axis=-1)[...,idx]
        fake=np.exp(np.concatenate([np.zeros_like(lr[...,:1]),lr],axis=-1).cumsum(-1))
        np.testing.assert_allclose(assemble(ix[None,:])[0],pezzo(fake),atol=1.e-12)
    bs=np.concatenate([confronto(stati(assemble(b),anni)) for b in np.array_split(draws,50)])
    # Metodo simultaneo max |t| con ricampionamento centrato sulla stima storica.
    sd=bs.std(0,ddof=1);z=np.abs(bs-actual)/np.where(sd>1.e-9,sd,np.inf)
    return actual,sd,z.reshape(len(draws),-1).max(1),np.quantile(bs,[.025,.975],axis=0)
if __name__=='__main__':
    draws=np.random.default_rng(20261228).integers(0,34,size=(10000,6))
    result=[esegui(m,draws) for m in areas]
    critical=np.quantile(np.maximum.reduce([r[2] for r in result]),.95)
    print('Famiglia',3*4*(len(labels)-1),'repliche',len(draws),'critico',critical)
    rows=[]
    for m,(act,sd,z,pct) in zip(areas,result):
        for (i,j,k),v in np.ndenumerate(act):
            radius=critical*sd[i,j,k]
            rows.append([m,labels[i+1],['catalogo','panieri'][j],['CAGR','maxDD'][k],v,sd[i,j,k],v-radius,v+radius,*pct[:,i,j,k]])
    intv=pd.DataFrame(rows,columns='area metodo ambito metrica scarto sd sim_inf sim_sup sing_inf sing_sup'.split())
    write('intervalli',intv)
    df=pd.read_csv(p/'criteri.csv')
    df['ICfav']=df.metodo.map((intv[intv.metrica=='maxDD'].groupby('metodo').sim_inf.min()>0).to_dict())==True
    df['ICavverso']=df.metodo.map((intv.groupby('metodo').sim_sup.min()<0).to_dict())==True
    df['robusto']=df.base_ok&df.stress&df.ICfav&~df.ICavverso
    write('verdetto',df)
    print(df.iloc[:,15:].sum().to_string())
