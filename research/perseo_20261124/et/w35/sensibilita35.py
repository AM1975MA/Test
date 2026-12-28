"""Verifica esplorativa dopo W35B. Nessuna nuova regola."""
from supplemento35 import *
def single(m,g):
    z,d,fer,state,dist=mot.setup(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    with np.load(q/f'stime_{g}_{m}.npz') as ar:a={k:ar[k] for k in ['ix','f','null','caduta']}
    with np.load(q/f'run_{g}_{m}.npz') as ar:
        a['U']=ar['U'];ids=ar['ids'];weights=ar['pesi'];ref={j:ar['v'+str(j)] if j==0 else ar['v'+str(j)][ar['r'+str(j)]] for j in range(7)}
    src,_=liq.R.proposte(z,d,fer,state,dist,end)
    base={'TEMPI':src['TEMPI']}
    for label,method in [('Q_R','SENZA_VETO'),('G_R','GRADI'),('RELATIVA','RELATIVA')]:
        pl=[x.copy() for x in src['TEMPI']];i=nomi.index(method)
        pl[0][:-1]=ids[i];pl[1][:-1]=weights[i];pl[7][:-1][ids[i]!=ids[1]]=0
        if label=='G_R':
            ix=a['ix'];r=ix.searchsorted(np.arange(end),'right')-1
            u=a['U'][r]
            pl[1][:-1]=fer*np.where(u< -2*cost,0,np.where(u< -cost,.5,1))
        base[label]=tuple(pl)
    book,flags=crea(base,a,end)
    exact=[];x=[];vlist=[]
    ix=a['ix']
    for k in names:
        vv,ff,_,_,_=run(m,k,book[k],0,end,'positivo',{})
        assert hashlib.sha256(vv.tobytes()+ff.tobytes()).hexdigest()==compare.loc[m,g,'positivo',k]
        vlist.append(vv)
        vol=CAP.market_volume[m][ff['day'],ff['id']]
        exact.append([m,g,k,len(ff),int((np.abs(ff['qty'])>vol).sum()),int((np.abs(ff['qty'])>.10*vol).sum())])
        if g!='FULL' or k not in ['LENTO_U','REL_R']:continue
        parent='TEMPI' if k=='LENTO_U' else 'RELATIVA'
        src=base[parent];pl=book[k]
        for j,scen in enumerate(scene[:5]):
            v0=ref[j][0];vp=ref[j][nomi.index(parent)]
            v,f0,_,_,_=run(m,k,pl,0,end,scen,{})
            assert hashlib.sha256(v.tobytes()+f0.tobytes()).hexdigest()==compare.loc[m,g,scen,k]
            for r,c in zip(*np.nonzero(pl[1][ix]!=src[1][ix])):
                t=ix[r];stop=ix[r+1] if r+1<len(ix) else end
                new=list(pl);new[1]=pl[1].copy();new[1][t:stop,c]=src[1][t:stop,c]
                without,f,_,_,_=run(m,k,new,0,end,scen,{})
                np.testing.assert_equal(without[:t+1],v[:t+1])
                np.testing.assert_equal(f[f['day']<t],f0[f0['day']<t])
                data=metric(np.stack([v0,vp,v,without]),days)
                v1=data['Calmar'];ca=data['CAGR']
                x.append([m,k,parent,scen,days[t].date(),c+1,ca[2]-ca[3],v1[2]-v1[3],v1[3]-v1[0],v1[3]-v1[1]])
    np.savez_compressed(q/f'b_{g}_{m}.npz',v0=np.stack(vlist))
    return exact,x
def process(g):return [single(m,g) for m in aree]
if __name__=='__main__':
    mot.mot.s.setup_market()
    compare=pd.read_csv(q/'universiB.csv.gz').set_index(['area','gruppo','scenario','metodo']).impronta
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        a,b=zip(*sum(pool.map(process,gruppi,chunksize=1),[]))
    save('capienzaB',pd.DataFrame(sum(a,[]),columns='area gruppo metodo ordini oltre100 oltre10'.split()))
    save('esclusioniB',pd.DataFrame(sum(b,[]),columns='area metodo base scenario data posto effetto_CAGR effetto_Calmar senza_BP senza_base'.split()))
    print(len(a)*len(names),len(sum(b,[])))
