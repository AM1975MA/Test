"""F14. Previsioni interne ed esterne. Gli esiti vengono assegnati dopo la stima."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from criteri import G,eta
assert __debug__
def stati(H,T,I,h):
    v=h-1
    a,b,c=np.log(T),np.log(I),np.log(H)
    def d(x,j):return x[v]-x[v-j]
    st=[d(z,u)>0 for z in [a,b,a-b] for u in [5,21,63]]
    rel=a-b
    return np.column_stack(st+[d(c-b,5)>0,d(c-b,21)>0,d(rel,5)>rel[v-5]-rel[v-10],
                                  eta(T)[v]>=63,eta(H)[v]>=63]).astype(int)
def classe(y,v,s):
    r=y[v]-y[v-21]
    return np.where(abs(r)<=s,1,np.where(r>0,3,np.where(y[v]>y[v-5],2,0)))
def target(H,Z,I,h,s):
    b=h+22;ok=b<len(Z);a=h[ok]+1;b=b[ok]
    y=np.full((len(h),7),np.nan)
    y[ok,:4]=np.eye(4)[classe(np.log(I),b,s[ok])]
    y[ok,4:]=np.column_stack((Z[b]<Z[a],H[b]/H[a]>=1.1,I[b]<=I[a]))
    return y
def fit(days,H,Z,I):
    h=np.flatnonzero(~pd.DatetimeIndex(days).to_period('W-SUN').duplicated())
    h=h[(h>=64)&(h<len(days)-1)]
    end=h+22;r=np.log(I)
    s=np.array([.5*np.std(np.diff(r[b-64:b]),ddof=1)*np.sqrt(21) for b in h])
    state=classe(r,h-1,s)
    x=np.column_stack((stati(H,Z,I,h),np.eye(4,dtype=int)[state]))
    p=np.full((len(h),4,7),np.nan);sel=np.full((len(h),4),-1,int)
    mse=np.full((len(h),4,4),np.nan)
    pred=np.full((len(h),7),np.nan);last=np.full(len(h),-1)
    n=np.zeros(len(h),int);size=n.copy()
    y=np.full_like(pred,np.nan);start=0
    for i,b in enumerate(h):
        stop=np.searchsorted(end,b-5,side='right')
        if stop>start:
            assert end[stop-1]<=b-5
            y[start:stop]=target(H[:b-4],Z[:b-4],I[:b-4],h[start:stop],s[start:stop])
            start=stop
        n[i]=stop
        if stop:last[i]=end[stop-1]
        if stop<26:continue
        k=np.arange(stop);u=y[k];assert np.isfinite(u).all()
        avg=u.mean(0);tm=np.exp2((k-i)/26.);loc=np.exp2(-np.count_nonzero(x[k]!=x[i],axis=1)/2.)
        scores=[avg,np.average(u,axis=0,weights=tm)]
        for w in (loc,tm*loc):scores.append((w@u+4*avg)/(w.sum()+4))
        p[i]=np.stack(scores)
        z=k[np.isfinite(p[k,0,0])][-52:];size[i]=len(z)
        if len(z):
            loss=np.mean((p[z]-y[z,None,:])**2,axis=0)
            mse[i]=np.column_stack((loss[:,:4].sum(1),loss[:,4:]))
        sel[i]=np.argmax(mse[i]<=mse[i].min(0)+1.e-12,axis=0) if len(z)>=13 else 0
        pred[i]=p[i,sel[i,[0,0,0,0,1,2,3]],np.arange(7)]
    return dict(h=h,x=x,s=s,state=state,n=n,p=p,scelta=sel,pred=pred,base=p[:,0],ultimo=last,nval=size,mse=mse)
def flags(a,H):
    p=a['pred'];ok=np.isfinite(p[:,0]);h=a['h']
    lat=ok&(p[:,:4].argmax(1)==1)
    risk=p[:,4]>.50
    veto=(H[h-1]>H[h-6])|(p[:,5]>a['base'][:,5]+1.e-12)
    bounce=(a['x'][:,3]==1)&(a['x'][:,4]==0)
    return dict(lat=lat,risk=risk,veto=veto,bounce=bounce,fragile=bounce&(p[:,6]>.50))
def run(L,B,U,m):
    audit=[];log=[]
    with np.load(L/f'{m}_nav.npz') as ctrl,np.load(B/f'{m}_nav.npz') as ref:
        days=ctrl['days'];np.testing.assert_array_equal(days,ref['days'])
        mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        for g in G:
            H,I=[ctrl[f'lungo_{g}_c1_{k}'] for k in 'HI'];Z=ref[f'lungo_{g}_c1_Z']
            z=fit(days,H,Z,I);h=z['h']
            np.savez_compressed(U/f'{m}_{g}_fit.npz',**z)
            y=target(H,Z,I,h,z['s']);fg=flags(z,H)
            v=z['ultimo'];gap=np.where(v>=0,h-v,99999);assert gap.min()>=5
            cuts=0
            if g=='FULL':
                for c in [36,48,72]:
                    stop=mo[c]+1
                    short=fit(days[:stop],H[:stop],Z[:stop],I[:stop])
                    for k,b in short.items():np.testing.assert_array_equal(b,z[k][:len(b)])
                    cuts+=1
            audit.append(dict(area=m,gruppo=g,revisioni=len(h),emesse=np.isfinite(z['pred'][:,0]).sum(),
                 margine=gap.min(),prima=str(days[h[np.isfinite(z['pred'][:,0])][0]])[:10],tagli=cuts))
            for i,b in enumerate(h):
                a=dict(area=m,gruppo=g,t=int(np.searchsorted(mo,b,'right')-1),h=b,giorno=str(days[b])[:10],
                   ultimo=z['ultimo'][i],n=z['n'][i],fino=b+22,stato=z['state'][i],**{k:int(v[i]) for k,v in fg.items()})
                for k,v in [('esito',y),('p',z['pred']),('base',z['base']),('scelta',z['scelta'])]:
                    for j in range(v.shape[1]):a[k+str(j)]=v[i,j]
                log.append(a)
    for k,d in [('audit',audit),('previsioni',log)]:pd.DataFrame(d).to_csv(U/f'{m}_{k}.csv',index=False,float_format='%.13g')
    print(m,'OK',flush=True)
if __name__=='__main__':
    L,B,U=map(Path,sys.argv[1:4]);U.mkdir(exist_ok=True,parents=True)
    for m in sys.argv[4:] or ['TR','USA','EU']:run(L,B,U,m)
