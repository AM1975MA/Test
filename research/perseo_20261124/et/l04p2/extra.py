"""Scoring separato. Tutti i conteggi sono attribuiti al mese di arrivo."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['input','locked','solo']:subprocess.run(['sha256sum','--quiet','-c','p2/'+f+'.sha256'],check=True)
def save(x,path):pd.DataFrame(x).to_csv(path,index=False,float_format='%.10g')
def div(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def stats(v):
    tp,p,tn,n,st,harm,miss,fix,rev,hit,exact,sw,pairs=np.moveaxis(v,-1,0)
    return dict(BA=50*(div(tp,p)+div(tn,n)),H=100*div(harm,st),E=100*div(exact,rev),Ceff=100*div(fix,miss),
      stable=st,harm=harm,errors=miss,fix=fix,false=harm+fix,reversed=rev,hit=hit,exact=exact,
      T=100*div(hit,rev),F=100*div(harm+fix,st),pairs=pairs,switches=sw,tpr=100*div(tp,p),tnr=100*div(tn,n))
metrics=['BA','F','H','E'];bound=np.array([-2,0,0,-5]);direction=np.array([1,-1,-1,1])
def group(t,w):
    if w.ndim==1:return np.bincount(t,w,minlength=34)[:,None]
    return np.stack([np.bincount(t,x,minlength=34) for x in w.T],1)
def score(sel,disjoint=False,scope=None):
    ix=np.flatnonzero(sel&ex);t=month[ix];pos=up[ix,None]
    key=t*(1+fam.max())+fam[ix];w=1/np.bincount(key)[key]
    w=(w/np.bincount(t,w)[t])[:,None]
    right=(calls[ix]>0)==pos
    conf=[group(t,w*z) for z in [pos&right,pos,~pos&right,~pos]]
    both=sel&(prev>=0)&sel[prev]
    if disjoint:both&=(day-day[prev]>=20)
    a=np.flatnonzero(both);chg=calls[a]!=calls[prev[a]]
    extra=[group(month[a],chg),group(month[a],np.ones(len(a)))]
    b=a[ex[a]&ex[prev[a]]]
    if scope=='regular_current':b=b[regular[b]]
    p=prev[b];t=month[b]
    st=(up[b]==up[p])[:,None];old=(calls[p]>0)==up[p,None];new=(calls[b]>0)==up[b,None]
    trans=[group(t,z) for z in [st,st&old&~new,st&~old,st&~old&new,~st,~st&(calls[b]!=calls[p]),~st&old&new]]
    v=np.stack(np.broadcast_arrays(*(conf+trans+extra)),2)
    return v
def blocks(seed):
    rng=np.random.default_rng(seed)
    for L in (3,6):
        ix=(rng.integers(0,34,size=(10000,(34+L-1)//L,1))+np.arange(L))%34
        ix=ix.reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34))
        np.add.at(count,(np.arange(10000)[:,None],ix),1)
        yield L,count
def effects(v):
    ref=stats(v.sum(0));res={}
    for L,C in simulations:
        u=stats((C@v.reshape(34,-1)).reshape(10000,*v.shape[1:]))
        for metric in metrics:
            x=u[metric][:,1:]-u[metric][:,:1]
            res[L,metric]=np.nanquantile(x,[.025/64,1-.025/64],axis=0)
    for h,k in enumerate(names):
        rec=dict(m=m,g=g,rule=k,n_override=(sel&ex&(calls[:,h]!=calls[:,0])).sum(),**{a:b[h] for a,b in ref.items()})
        if h:
            point=True;robust=True
            for key,sg,b in zip(metrics,direction,bound):
                delta=ref[key][h]-ref[key][0]
                rec['d'+key]=delta
                point &= (delta-b)*sg>0
                for L in (3,6):
                    lo,hi=res[L,key][:,h-1]
                    rec[f'lo{L}_{key}']=lo;rec[f'hi{L}_{key}']=hi
                    robust &= ((lo if sg==1 else hi)-b)*sg>0
            rec['point']=point;rec['bands']=point and robust
        action.append(rec)
def matched(take,scope):
    ind=np.flatnonzero(take);r=(np.sign(y[ind])!=sign[ind])&ex[ind]
    z=month[ind]*2+(sign[ind]>0)
    def by(w):return np.bincount(z,w,minlength=68).reshape(34,2)
    for k,j in enumerate(events[ind].T):
        a,b=by(j),by(~j)
        for min_n in (1,5):
            keep=(a>=min_n)&(b>=min_n);use=keep.any(1)
            p=div(by(j&r),a);q=div(by(~j&r),b)
            d=np.where(keep,100*(p-q),0.).sum(1)/np.maximum(1,keep.sum(1))
            rec=dict(m=m,g=g,scope=scope,event=k+1,min_n=min_n,n=j.sum(),reversed=(j&r).sum(),
                     n_used=a[keep].sum(),strata=keep.sum(),dates=use.sum(),delta=d[use].mean() if use.any() else np.nan)
            ok=use.sum()>=10 and a[keep].sum()>=30
            for L,C in sims:
                w=div(C@d,C@use)
                lo,hi=np.nanquantile(w,[.025/8,1-.025/8]) if use.any() else (np.nan,np.nan)
                bad=np.isnan(w).sum()
                rec.update({f'lo{L}':lo,f'hi{L}':hi,f'nan{L}':bad})
                ok=ok and lo>0 and bad<100
            rec['support']=ok
            adjustment.append(rec)
action=[];adjustment=[]
sims=list(blocks(23073));simulations=list(blocks(23072))
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');x=r['X'];bits=r['bits'];groups=list(r['groups'])
    p=np.load('priv4/'+m+'.npz');day=p['day'];prev=p['prev']
    a=np.load('privP2/'+m+'_solo.npz');calls=a['calls'];names=list(a['labels']);events=a['events']
    b=np.load('privP2/'+m+'.npz');regular=b['regular'];sign=b['orient'];active=b['active']
    fam=x[:,2].astype(int);month=x[:,-1].astype(int)
    y=np.load('priv3/y'+m+'.npy');ok=np.isfinite(y);ex=ok&(abs(y)>=.03);up=y>0
    for g in ['A2_dec','cat']:
        sel=(bits[-1]&(1<<groups.index(g)))!=0
        effects(score(sel))
        take=sel&(prev>=0)&sel[prev]&active&ex[prev]
        for tag,scope in [('extreme',ex),('regular',ex&regular),('all_known',ok)]:
            matched(take&scope,tag)
save(action,'p2/solo.csv')
save(adjustment,'p2/strata.csv')
print('EXTRA_OK')
