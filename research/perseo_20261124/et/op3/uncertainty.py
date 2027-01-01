from common3 import *
def main():
    v=pd.read_parquet(D/'confronti_mese.parquet')
    b=v.query('gruppo=="FULL" and sc=="c1" and mese<"2025"')
    def mat(k):
        return b.pivot(index='mese',columns='area',values=k)[AREAS].to_numpy()
    flag=mat('stallo')>0
    ci=[]
    for h in [3,6]:
        ix=((np.random.default_rng(20270101+h).integers(36,size=(4999,36//h,1))+np.arange(h))%36).reshape(4999,36)
        for k,r in [('AK','Z'),('AK','A2'),('AKr','A2r'),('A2','Z')]:
            for typ_,mask in [('stallo',flag),('periodo',np.ones_like(flag))]:
                # Ricampionamento sulle date di calendario, incluse le sequenze prive di intervento.
                def ret(x):
                    a=np.log1p(mat(x)/100)*mask
                    return 100*np.expm1(a.sum(0)),100*np.expm1(a[ix].sum(1))
                p,a=ret(k);q,c=ret(r);obs=p-q;draw=a-c
                se=draw.std(0,ddof=1);z=np.quantile((abs(draw-obs)/np.maximum(se,1e-10)).max(1),.95)
                for i,m in enumerate(AREAS):
                    ci.append(dict(area=m,metodo=k,rif=r,fase=typ_,blocco=h,extra=obs[i],inf=obs[i]-z*se[i],sup=obs[i]+z*se[i],senza_date=(mask[ix].sum(1)[:,i]==0).sum()))
    save3(ci,'intervalli')
    print(pd.DataFrame(ci).query('fase=="stallo" and metodo=="AK"').round(3).to_string(index=False))
if __name__=='__main__':main()
