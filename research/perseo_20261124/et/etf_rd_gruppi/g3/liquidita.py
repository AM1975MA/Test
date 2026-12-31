"""G3L. Un sostituto simile solo in caso di insufficiente capienza stimata."""
from rapido import *
def assign(e,g,ids,w,q,z):
    n,N=e['op'].shape
    grp=e['meta']
    avail=np.ones(N,bool) if g=='FULL' else grp[g].to_numpy(bool).copy()
    bm=int(e['bm']);avail[bm]=False
    listing=pd.to_datetime(grp.listing,errors='coerce').values if e['m']=='TR' else None
    new=ids.copy();prev={};events=[]
    for t in range(n):
        who={j:a for a,j in enumerate(ids[t]) if w[t,a]>0 and j<N and q[t,0]>0}
        cur={};taken=set(who)
        for j in who.keys()&prev.keys():
            d=prev[j]
            if j!=d and (d in taken or not e['ok'][t-1,d]):d=j
            cur[j]=d;taken.add(d)
        for j in sorted(who.keys()-prev.keys(),key=lambda j:(-w[t,who[j]],j)):
            cur[j]=j
            if j==bm or t<64:continue
            val=z['c1'][t-1]*.95*w[t,who[j]]*q[t,0]
            cap=np.nan_to_num(e['med'][t]*.01*e['op'][t-1])
            row=[t,j,val,cap[j],int(cap[j]<val),0,-1,0,0,0,0];events.append(row)
            if cap[j]>=val:continue
            valid=(e['cnt'][t-1]-e['cnt'][t-64])==63
            if not valid[j]:continue
            possible=valid&avail&(cap>=max(val,2*cap[j]))
            possible[list(taken)]=False
            if listing is not None:possible&=(listing<=e['days'][t-1])
            candidates=np.flatnonzero(possible);row[5]=len(candidates)
            if not len(candidates):continue
            x=e['r'][t-63:t,j];A=e['r'][t-63:t,candidates]
            if x.std()<1e-10:continue
            corr=(x-x.mean())@A/len(x)/x.std()/A.std(0).clip(min=1e-10)
            dev=np.sqrt(np.mean((A-x[:,None])**2,axis=0))
            ok=(corr>=.90)&(dev<=.5*x.std())
            if not ok.any():continue
            b=np.argmin(np.where(ok,dev,np.inf));d=candidates[b]
            row[6:]=[d,cap[d],corr[b],dev[b],int(e['family'][j]==e['family'][d])]
            cur[j]=d;taken.add(d)
        for j,a in who.items():new[t,a]=cur[j]
        assert len(set(cur.values()))==len(cur)
        prev=cur
    return new,np.array(events).reshape(-1,11)
def assess(e,g):
    fn=file(e,g,'liq')
    if fn.exists():return
    start=time.time()
    fast,audit,ids,w,q,h,end=compiled(e,g)
    inp=getclosurevars(fast).nonlocals['inp']
    base=load(file(e,g));new,ev=assign(e,g,ids,w,q,base)
    inp[-6]=np.ascontiguousarray(new,'i')
    b=getclosurevars(audit).nonlocals;sim=ctx(e,g)[3]
    info=dict(alternative=new,eventi=ev)
    if g=='FULL':
        for j in (36,48,72):
            t=int(e['mo'][j]);small=e.copy()
            for k in ('days','op','med','ok','r','cnt'):small[k]=e[k][:t]
            test,events=assign(small,g,ids[:t],w[:t],q[:t],base)
            np.testing.assert_array_equal(test,new[:t]);np.testing.assert_array_equal(events,ev[ev[:,0]<t])
    for sc in S:
        y,o,_=fast(sc)
        if g=='FULL':
            old=ids.copy()
            try:
                ids[:]=new;yy,oo,*_=sim(sc);verify(y,o,yy,oo)
            finally:ids[:]=old
        if np.array_equal(new,ids):verify(y,o,base[sc],base[sc+'o'])
        a=verifica.conto(e,sc,0,new,w,q,b['br'],b['cp'],b['dist'],y,o)
        info[sc+'W']=y;info[sc+'Wo']=o
        info['check_'+sc+'W']=[a[x] for x in ('saldi','ordini','costi','errore_max','cassa_min','margine_min','oltre_due','stop','max_titoli')]
    np.savez(fn,**info);print(e['m'],g,len(ev),int(ev[:,4].sum()),int((ev[:,6]>=0).sum()),round(time.time()-start,2),flush=True)
if __name__=='__main__':
    for m in ['TR','USA','EU']:
        e=area(m);market(e)
        for g in sys.argv[1:] or G:assess(e,g)
