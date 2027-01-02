"""Regole R e L senza taratura e confronto P21."""
from base import *
def decide(e,ids,w,q,offset):
    n=len(q); start,swap,move=calendar(ids,w,q)
    z=plans(q);bm=int(e['bm'])
    action=np.zeros((n,2),bool)
    reason=np.zeros(n,int)
    op=e['op'];dw=e['div'];ok=e['ok']
    meta=[]
    for h,end in zip(start,np.r_[start[1:],n]):
        if q[h,1]==0:continue
        t=h-1-offset
        ix=ids[h][w[h]>0]
        if t<21 or len(ix)==0 or np.any(ix>=op.shape[1]):
            reason[h:end]=-1;continue
        a=np.r_[ix,bm]
        sl=slice(t-21,t+1)
        if not (ok[sl,a].all() and (op[sl,a]>0).all() and np.isfinite(op[sl,a]).all() and np.isfinite(dw[sl,a]).all()):
            reason[h:end]=-1;continue
        assert t<h and h<end<=n
        x=np.log((op[t-20:t+1,a]+dw[t-20:t+1,a])/op[t-21:t,a])
        r=np.stack([x[-5:].sum(0),x.sum(0)])
        relative=r[:,:-1]-r[:,[-1]]
        leader=(relative>1.e-12).all(0).any()
        allweak=(relative< -1.e-12).all()
        reason[h:end]=1 if leader else 2 if allweak else 3
        if q[h,1]==.25:action[h:end,:]=leader
        else:action[h:end,0]=allweak;action[h:end,1]=not leader
        meta.append([h,t,end-h,int(leader),int(allweak)])
    ans=[np.where(mask[:,None],z['G6B'],q) for mask in action.T]
    return ans,reason,np.array(meta)
def test(e,ids,w,q,fullset=False):
    a=plans(q);(a['R'],a['L']),r,meta=decide(e,ids,w,q,0)
    (a['P21'],_),p,meta2=decide(e,ids,w,q,21)
    for k in C:
        np.testing.assert_array_equal(q.sum(1),a[k].sum(1))
        assert np.all((q==a[k])|(a['G6B']==a[k]))
    if fullset:
        for i in [125,337,575,801,1075,1421,1616]:
            # Tronca sia informazioni di prezzo sia piani futuri. L'ultima barra è nascosta.
            trunc={t:e[t][:i-1] for t in ['op','div','ok']};trunc['bm']=e['bm']
            for off,base,names in [(0,r,['R','L']),(21,p,['P21'])]:
                plans2,reason,_=decide(trunc,ids[:i],w[:i],q[:i],off)
                for k,v in zip(names,plans2):np.testing.assert_array_equal(a[k][:i],v)
                np.testing.assert_array_equal(reason,base[:i])
        np.savez_compressed(PR/(e['m']+'_segnali.npz'),stato=r,stato21=p,decisioni=meta,decisioni21=meta2)
    return a,r
if __name__=='__main__':
    rows=[];ms=[];counts=[]
    for m in AREAS:
        e=area(m)
        run,ids,w,q=sim(e,'FULL')
        qs,state=test(e,ids,w,q,True)
        r,s=full(m,e,qs,ids,w,run,C)
        rows+=r;ms+=s
        for b in [.25,.5,.75]:
            mask=q[:,1]==b
            counts.append(dict(area=m,livello=b,sedute=mask.sum(),incompleti=(mask&(state==-1)).sum(),
                    leader=(mask&(state==1)).sum(),deboli=(mask&(state==2)).sum(),misti=(mask&(state==3)).sum(),
                    **{k:np.sum(mask&(q[:,1]!=qs[k][:,1])) for k in C}))
        print(m,len(r),flush=True)
    save(rows,'prove')
    save(ms,'mesi_prove')
    save(counts,'segnali')
