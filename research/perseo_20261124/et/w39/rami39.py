"""W39B. Stesso motore, spazi d'azione limitati alla presenza o all'assenza del titolo."""
from motore39 import *
import motore39 as core
config=[(*c,a,h,k) for c in ctx for a in range(2) for h in (5,20) for k in (10,5)]
cfg=np.array(config);cid=np.array([ctx.index(x[:3]) for x in config])
def locate(b=2,s=0,r=0,a=0,h=5,k=10):return config.index((b,s,r,a,h,k))
fixed={'NUOVI':locate(),'DETENUTI':locate(k=5)}
arms={u+'_R':np.flatnonzero(cfg[:,5]==cfg[i,5]) for u,i in fixed.items()}
adaptive=list(arms);trans={}
def scegli(V,mo,days):
    picks=[];sc=[];ends=[]
    for j,start in enumerate(mo[:-1]):
        val=np.zeros(len(config));stop=-1
        if j>=25:
            stop=mo[j-1];start0=mo[max(0,j-1-36)]
            assert 18<=start-stop and stop>start0
            stats=metric(V[:,start0:stop+1],days[start0:stop+1])
            val=np.clip(stats['Calmar'],-5.,5.)+.5*np.clip(stats['Sortino'],-5.,5.)
        cand={k:ix[val[ix].argmax()] for k,ix in arms.items()}
        for k,r in trans.items():cand[k]=r[cand[k[:-1]+'0']]
        picks.append([cand[k] for k in adaptive]);sc.append(val);ends.append(stop)
    return np.array(picks).T,np.array(sc),np.array(ends)
def options(fore):
    # Quattro scenari di possesso del conto. (configurazione, revisione, stato)
    n=fore.shape[2];out=np.zeros((len(cfg),n,4),np.uint8)
    for j in range(8):
        for a in range(2):
            for pooled in [0]:
                scores=np.full((n,4,8),-np.inf)
                for bits in range(4):
                    for c in range(2):
                        st=(bits>>c)&1;v=fore[j,2 if pooled else st,:,c]
                        scores[:,bits,c*4+(0 if st else 3)]=v[:,0]
                        scores[:,bits,c*4+(2 if st else 1)]=v[:,1+a]
                scores=np.where(np.isfinite(scores),scores,-np.inf)
                for k in [10,5]:
                    # uscita prevale sul cambio, attesa sull'ingresso in caso di parità
                    order=[0,2,3,1,4,6,7,5];cols=[c for c in order if not k or k&(1<<(c%4))]
                    v=scores[:,:,cols];mx=v.max(2);act=np.asarray(cols)[v.argmax(2)]+1
                    for h in (5,20):out[locate(*ctx[j],a,h,k)]=np.where(mx>h,act,0)
    return out
def rules(ps,ix,end,alt,book,choice,mo):
    if np.ndim(choice)==0:
        i=int(choice);return ps[cid[i]],book[i],alt[:,cfg[i,3]],np.full(len(ix),cfg[i,2])
    ixmo=mo.searchsorted(ix,'right')-1
    sel=choice[ixmo];op=book[sel,np.arange(len(ix))]
    periods=ix.searchsorted(np.arange(end),'right')-1
    d=cid[sel[periods]]
    pl=copia(ps[d[0]])
    for i in np.unique(d):
        ticks=np.flatnonzero(d==i)
        for idx in (1,6,7):pl[idx][ticks]=ps[i][idx][ticks]
    return pl,op,alt[np.arange(len(ix)),cfg[sel,3]],cfg[sel,2]

def single(pair):
    g,m=pair;z,ps,ix,alt,base,fore=prep(g,m);mo=z['mo'];end=mo[-1];days=pd.DatetimeIndex(z['dates'])
    book=options(fore);cut=mo[48];n=sum(ix<cut);small=options(fore[:,:,:n])
    np.testing.assert_equal(small,book[:,:n])
    def conto(i):return simulate(m,rules(ps,ix,end,alt,book,i,mo),ix,end,z['keep'])
    V=np.stack([conto(i)[0] for i in range(len(cfg))])
    picks,sc,last=scegli(V,mo,days)
    pp,ss,ll=scegli(V[:,:cut+1],mo[:49],days[:cut+1])
    np.testing.assert_equal(pp,picks[:,:48]);np.testing.assert_equal(ss,sc[:48])
    accounts={};vs=[];sig=[];rows=[]
    for tag,i in list(fixed.items())+list(zip(adaptive,picks)):
        v,f,lim,er,act,held,pl=conto(i)
        short=rules(ps,ix[:n],cut,alt[:n],small,i if np.ndim(i)==0 else i[:48],mo[:49])
        vx,fx,_,_,ax,hx,_=simulate(m,short,ix[:n],cut,z['keep'])
        assert np.array_equal(vx,v[:cut+1]) and np.array_equal(fx,f[f['day']<cut])
        assert np.array_equal(ax,act[:n]) and np.array_equal(hx,held[:n])
        assert set((act[act>0]-1)%4).issubset({1,3} if tag.startswith('NUOVI') else {0,2})
        rows.append(w.record(m,g,tag,'cap_rit',f,v,lim,w.exposure(m,v,f),days))
        accounts[tag]=pl;vs.append(v);sig.append(act)
    args=core.rules(ps,ix,end,alt,core.options(fore),core.fixed['SOLO_E'],mo)
    accounts['SOLO_E']=simulate(m,args,ix,end,z['keep'])[-1]
    for j,s in enumerate(w.scenes):
        if j==3:continue
        for tag in ['NUOVI','DETENUTI','SOLO_E']:
            v,f,lim,er=w.run(m,tag,accounts[tag],end,s)
            assert z['keep'][f['id']].all()
            rows.append(w.record(m,g,tag,s,f,v,lim,w.exposure(m,v,f),days));vs.append(v)
    np.savez_compressed(Q/f'rami_{g}_{m}.npz',v=vs,azioni=sig,scelte=picks,score=sc,last=last)
    print(g,m,flush=True)
    return rows
def job(pair):
    try:return single(pair)
    except Exception:traceback.print_exc();raise
if __name__=='__main__':
    data=batch(job);priv('universiB',sum(data,[]))
    salva('configurazioniB',cfg,'base stop rientro rango soglia azioni'.split())
