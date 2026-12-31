"""Estensione G3T. Tassi osservati con due sedute di prudenza."""
from rapido import *
import hashlib
def curve(e):
    src=P/'treasury.csv'
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='6129a2afb5bf14bed8927391959fc645585db32b009156c0e4e83d5a8705286b'
    tbl=pd.read_csv(src,index_col=0,parse_dates=True)
    assert len(tbl)==1960 and tbl.index.is_unique and tbl.index.is_monotonic_increasing and tbl.notna().all().all()
    dates=e['days'].astype('datetime64[D]');stamps=tbl.index.values.astype('datetime64[D]')
    # Due sedute antecedenti all'inizio solo per completare la prima differenza.
    prev=stamps[stamps<dates[0]][-2:]
    cutoff=np.r_[prev,dates[:-2]]
    i=np.searchsorted(stamps,cutoff,side='right')-1
    assert (stamps[i]<=cutoff).all() and (stamps[i]<dates).all() and (cutoff-stamps[i]).max()<=np.timedelta64(4,'D')
    v=tbl.values[i]
    def delta(k):return np.round(v[:,:2]-v[np.maximum(0,np.arange(len(i))-k),:2],6)
    d63=delta(63);d21=delta(21)
    out=np.zeros(len(v),bool);low=d63.min(1)
    for t in range(63,len(v)):out[t]=low[t]>=(.25 if out[t-1] else .50)
    return np.c_[d21,d63,v[:,1]-v[:,2]],low,out,stamps[i]
def regimes(e,ids,w,q,macro):
    x,low,on,_=macro;n=len(q);t=np.arange(n)
    wt=w/np.maximum(w.sum(1,keepdims=True),1.e-10)
    j=ids.clip(0,e['op'].shape[1]-1)
    def r(a,k):return e['sum'][np.maximum(0,t-1),a]-e['sum'][np.maximum(0,t-1-k),a]
    def plan(k):return sum(r(j[:,a],k)*wt[:,a] for a in range(2))
    weak=(r(int(e['bm']),63)<0)&(t>=64)
    guard=(plan(21)>0)&(plan(63)>0)
    fallback=weak&~guard
    rule=on&fallback
    return dict(R=rule,I=fallback,U=on,L=np.r_[np.zeros(21,bool),on[:-21]]&fallback,D=rule)
def runRates(e,g,macro):
    t0=time.time();fn=file(e,g,'tassi')
    if fn.exists():return
    fast,audit,ids,w,q,h,end=compiled(e,g)
    base=load(file(e,g))
    X,_=features(e,g,ids,w,q,h)
    x,low,on,dates=macro
    XH=np.c_[X,x[h],low[h]*X[:,1],low[h]*X[:,4]]
    gate,info=estimate(h,XH,base['effects'])
    rules=regimes(e,ids,w,q,macro)
    if g=='FULL':
        sim=ctx(e,g)[3]
        for k in [len(h)//3,len(h)//2,len(h)*3//4]:
            alt=base['effects'].copy();alt[h+23>=h[k-1]]=np.nan
            gates,c=estimate(h[:k],XH[:k],alt[:k])
            np.testing.assert_array_equal(gates['P'],gate['P'][:k])
            for key in ['pred','sel','last']:np.testing.assert_array_equal(c[key],info[key][:k])
        for j in (36,48,72):
            t=int(e['mo'][j]);small=dict(days=e['days'][:t])
            for a,b in zip(macro,curve(small)):np.testing.assert_array_equal(a[:t],b)
    info['gate_H']=gate['P']
    for k in 'RIULDH':
        adj=q.copy()
        if k=='H':adj=adjust(q,h,end,gate['P'])
        else:
            adj[rules[k],0]*=0. if k=='D' else .5
            info['gate_'+k]=rules[k]
        info['giorni_'+k]=adj[:,0]!=q[:,0]
        for sc in S:
            tok=sc+k;y,o,c=fast(sc,adj)
            if g=='FULL':
                # Replica Python di tutti i nuovi conti integrali
                yy,oo,l,cnt=sim(sc,adj)
                verify(y,o,yy,oo);assert cnt['anticipati']==0 and l[-1]<1.e-6
            a=audit(sc,y,o,adj)
            info[tok]=y;info[tok+'o']=o
            info['check_'+tok]=[a[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')]
    tmp=P/('tmp_'+e['m']+'_'+g+'.npz');np.savez(tmp,**info);tmp.replace(fn)
    print(e['m'],g,len(h),round(time.time()-t0,2),flush=True)
if __name__=='__main__':
    for m in ['TR','USA','EU']:
        e=area(m);market(e);macro=curve(e)
        for g in sys.argv[1:] or G:runRates(e,g,macro)
