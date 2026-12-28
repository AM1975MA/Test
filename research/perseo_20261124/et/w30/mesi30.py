"""Esclusione di un mese anche sui 90 panieri. Nessun aggiornamento dei portafogli."""
from risultati30 import *
def test():
    out=[];r=[]
    for m in areas:
        d,mo=read('FULL',m)
        v=[]
        for g in groups:
            with np.load(q/f'run_{g}_{m}.npz') as x,np.load(q/f'b_{g}_{m}.npz') as y:
                v.append(unisci(x['v'][:,0],y['v'][:,0]))
        v=np.stack(v,axis=1)
        for t,(a,b) in enumerate(zip(mo,mo[1:])):
            r2=v[...,b+1:]*(v[...,a]/v[...,b])[...,None]
            path=np.concatenate([v[...,:a+1],r2],axis=2)
            calo=depth(path).min(-1)
            cagr=100*((path[...,-1]/10000)**(365.2425/((d[-1]-d[0]).days-(d[b]-d[a]).days))-1)
            dc=cagr-cagr[0];dd=calo-calo[0]
            for i,k in enumerate(labels):
                gc=dc[i,1:];gd=dd[i,1:];c=cagr[i,1:];h=calo[i,1:]
                out.append([m,k,str(d[a])[:7],dc[i,0],dd[i,0],np.median(gc),np.median(gd),sum(gc>1.e-8),sum(gd>1.e-8),sum((gc>=-1.e-8)&(gd>1.e-8)),sum(c-cagr[labels.index('UNICA'),1:]>1.e-8),np.quantile(c,.1),np.quantile(h,.1)])
        print(m,flush=True)
    data=pd.DataFrame(out,columns='area metodo mese dCAGR dmaxDD medC medDD batteBP riduceDD entrambi batteR p10 codaDD'.split())
    same=pd.read_csv(q/'mesi.csv')
    np.testing.assert_allclose(same.sort_values(['area','metodo','mese'])[['dCAGR_senza','dmaxDD_senza']].values,data.sort_values(['area','metodo','mese'])[['dCAGR','dmaxDD']].values,atol=1.e-7)
    write('privato/tagli',data)
    for (m,k),z in data.groupby(['area','metodo']):
        r.append([m,k,z.medC.min(),z.medC.max(),z.medDD.min(),z.medDD.max(),z.entrambi.min(),z.entrambi.max(),z.batteR.min(),z.batteR.max(),(z.medDD>1.e-8).sum(),((z.medDD>1.e-8)&(z.medC>=-1e-8)).sum()])
    write('esclusioni_panieri',pd.DataFrame(r,columns='area metodo minMedC maxMedC minMedDD maxMedDD minEntrambi maxEntrambi minR maxR mesiDD mesiEntrambi'.split()))
if __name__=='__main__':test()
