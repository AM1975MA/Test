"""Riesame nell'ordine originario. Togliere solo mesi interni, tenere tutte le date esterne."""
from metodi import stats,combine,score
from conti_f01 import *
def job(pair):
    g,m=pair;z,ps,ix,alt,base,fore=f.prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates']);keep=z['keep']
    with np.load(Q/f'conti_{g}_{m}.npz') as ar:
        v=np.vstack([ar['v'],ar['slots']])
        sel=ar['sel']
    with np.load(f.Q/f'run_{g}_{m}.npz') as ar:prior=ar['score']
    book=f.options(fore)
    S=np.zeros((4,82,len(v)))
    chunk=np.stack([stats(v[:,l:r+1]) for l,r in zip(mo,mo[1:])])
    nd=np.diff(days[mo].values)/np.timedelta64(1,'D')
    # Precalcolo delle traiettorie disgiunte delle finestre interne.
    for j in range(25,82):
        a,b=max(0,j-37),j-1;assert j-b==1 and mo[j]-mo[b]>=18
        for c,h in enumerate([None,a,(a+b-6)//2,b-6]):
            u=np.arange(a,b)
            if h is not None:u=u[(u<h)|(u>=h+6)]
            assert len(u)==b-a-6*(c!=0) and u[-1]<j-1
            q=chunk[u[0]]
            for d in u[1:]:q=combine(q,chunk[d])
            S[c,j]=score(q,nd[u].sum()/365.2425)
    np.testing.assert_allclose(S[0,:,:393],prior,atol=2.e-10,rtol=0.)
    out=[];picks=[];stored=[];tags=[]
    for c,label in enumerate(['inizio','centro','fine'],1):
        for k in ['attiva_0','attiva_1','LIBERA','soloE_1','rientro_0','rientro_1']:
            candidates=f.arms[k]
            pick=candidates[S[c,:,:393][:,candidates].argmax(1)]
            old=candidates[prior[:,candidates].argmax(1)]
            args=f.rules(ps,ix,end,alt,book,pick,mo)
            v1,o,lim,er,act,held,pl=f.simulate(m,args,ix,end,keep)
            picks.append(pick);stored.append(v1);tags.append(k)
            out.append([m,g,label,k,int((pick!=old).sum()),*metric(v1,days).values(),len(o),o['fee'].sum()])
        for j,k in enumerate(modi):
            pick=S[c,:,393+8*j:401+8*j].argmax(1)
            pl=piano(ps,j,pick,ix,mo)
            v1,o,lim,er=w.run(m,'BP',pl,end,'cap_rit')
            assert keep[o['id']].all() and er<1.e-7
            picks.append(pick);stored.append(v1);tags.append(k)
            out.append([m,g,label,k,int((pick!=sel[j]).sum()),*metric(v1,days).values(),len(o),o['fee'].sum()])
    np.savez_compressed(Q/f'varia_{g}_{m}.npz',v=stored,pick=picks,names=tags)
    print(m,g,flush=True)
    return out
if __name__=='__main__':
    data=f.batch(job)
    if not sys.argv[1:]:
        pd.DataFrame(sum(data,[]),columns='area gruppo omissione metodo cambi CAGR maxDD Calmar Sortino ordini costi'.split()).to_csv(Q/'riesame.csv.gz',index=False,float_format='%.13g',compression=dict(method='gzip',mtime=0))
