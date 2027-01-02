from confronta import *
def verify_prior():
    with np.load('tmp8/data/conto_TR/barre.npz') as z:
        o,lo,hi,close,vol,div,sp,obs=np.moveaxis(z['raw'],2,0);prev=z['pc']
    ok=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(close>0)&(o>0)&(o<=hi+1e-6)&(o>=lo-1e-6)
    day=np.arange(len(o))[:,None]
    last=np.maximum.accumulate(np.where(ok,day,-1),axis=0)
    a=load(PRV/'calcolo.npz');out=[]
    for d in [2,1,0]:
        for g in G:
            for k in NOMI:
                tag=g+'n'+str(d)+k
                b=a[tag+'o'];t=b['day'].astype(int);j=b['id'].astype(int)
                assert t.min()>0
                ix=last[t-1,j]
                assert (ix<t).all()
                valid=(ix>=0)&np.isclose(prev[t,j],close[ix,j],rtol=1.e-6,atol=1.e-7)
                old=(ix<t-1)&valid
                out.append(dict(paniere=g,ritardo=d,modello=k,eseguiti=len(t),ieri=((ix==t-1)&valid).sum(),precedente_valido=old.sum(),max_sedute=(t-ix)[valid].max(),irrisolti=(~valid).sum()))
    df=pd.DataFrame(out);csv(df,'vigilia',True)
    df['paniere']=np.where(df.paniere=='FULL','TR','30')
    r=df.groupby(['paniere','ritardo','modello'],as_index=False).agg(dict(eseguiti='sum',ieri='sum',precedente_valido='sum',max_sedute='max',irrisolti='sum'))
    csv(r,'vigilia');print(r.to_string(index=False))
if __name__=='__main__':verify_prior()
