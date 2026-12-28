from simula30 import *
from varianti import ricette,extra
def work(g):
    stats=[]
    for m in M:
        with np.load(od/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
        with np.load(od/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        mo=z['mo'];init,st,end=mo[[27,48,82]]
        dates=pd.DatetimeIndex(z['dates']);keep=z['keep']
        book=ricette(z,bank[m],end)
        err=0.;cut=mo[60 if g.endswith('A') else 72]
        r,l,o=bank[m]
        trunc={k:v.copy() for k,v in z.items()}
        for key,x in trunc.items():
            if key not in ('mo','keep','dates'):x[cut:]=0
        short=ricette(trunc,(r[:o+cut-1],l[:o+cut-1],o),cut)
        for k,pl in short.items():
            for a,b in zip(pl,book[k]):same(a[init:cut],b[init:cut])
        vout=np.empty((len(extra),len(scenes),end-st+1))
        lims=np.empty((len(extra),len(scenes),7),int);norders=0;data={}
        for j,k in enumerate(extra):
            for si,sc in enumerate(scenes):
                v,f,lim,e=conto30(m,book[k],st,end,sc)
                assert keep[f['id']].all()
                if si==0 and (g=='FULL' or j==0):
                    small=tuple(x.copy() for x in book[k])
                    for x in small:x[cut:]=0
                    v0,f0,_,_=conto30(m,small,st,cut,sc)
                    same(v0,v[:cut-st+1]);same(f0,f[f['day']<cut])
                vout[j,si]=v;lims[j,si]=lim
                norders+=len(f);err=max(err,e)
                data[k+'_'+sc]=f
        for i,k in enumerate(['ids','wt','mode','br','cap','shock','mult','shift']):
            data[k]=np.stack([book[label][i][st:end] for label in extra])
        data['v']=vout;data['lim']=lims
        np.savez_compressed(od/f'b_{g}_{m}.npz',**data)
        stats.append([g,m,err,norders])
    print(g,flush=True)
    return stats
if __name__=='__main__':
    setup_market()
    bank={m:ca.prices(m)[:3] for m in M}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        items=pool.map(work,groups if len(sys.argv)==1 else sys.argv[1:],chunksize=1)
    if len(sys.argv)==1:
        a=pd.DataFrame(sum(items,[]),columns='gruppo area errore ord_est'.split())
        a.to_csv(od/'contiB.csv',index=False)
        print(a.errore.max(),a.ord_est.sum())
