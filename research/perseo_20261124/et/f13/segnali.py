"""F13. Previsioni interne ed esterne. Gli esiti vengono assegnati dopo la stima."""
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
def calendario(days,weekly):
    dt=pd.DatetimeIndex(days)
    first=np.flatnonzero(~dt.to_period('W-SUN' if weekly else 'M').duplicated())
    h=first[(first>=64)&(first<len(dt)-1)]
    end=h+11 if weekly else first[np.searchsorted(first,h)+1]
    return h,end
def target(H,T,I,h,end,weekly):
    y=np.full((len(h),1 if weekly else 5),np.nan)
    ok=end<len(H)
    if weekly:
        a=h[ok]+1
        def win(j):return (H[a+j]>H[a])&(H[a+j]/H[a]>I[a+j]/I[a])
        y[ok,0]=(win(5)&win(10))
    else:
        a=h[ok];b=end[ok];ordinary=H[b]/H[a]<1.1
        r,s=[np.clip(np.log(v[b]/v[a]),-.15,.15) for v in (I,T)]
        y[ok,:2]=np.column_stack((ordinary,r-s))
        y[ok,2:]=np.where(ordinary[:,None],np.column_stack([r-s,r,s]),np.nan)
    return y
def fit(days,H,T,I,weekly=False):
    h,end=calendario(days,weekly);x=stati(H,T,I,h)
    half,nval,pre=(26,52,13) if weekly else (12,24,6)
    count=len(h);D=1 if weekly else 5
    p=np.full((count,4,D),np.nan);sel=np.full((count,D),-1,int)
    n=np.zeros((count,D),int);last=np.full_like(n,-1);size=n.copy()
    mse=np.full_like(p,np.nan);pred=np.full((count,D),np.nan)
    y=np.full((count,D),np.nan);start=0
    for i,b in enumerate(h):
        stop=np.searchsorted(end,b-5,side='right')
        if stop>start:
            assert end[stop-1]<=b-5
            y[start:stop]=target(H[:b-4],T[:b-4],I[:b-4],h[start:stop],end[start:stop],weekly)
            start=stop
        for js in ([np.arange(1)] if weekly else [np.arange(2),np.arange(2,5)]):
            j=js[0];k=np.flatnonzero(np.isfinite(y[:stop,j]));n[i,js]=len(k)
            if len(k):last[i,js]=end[k[-1]]
            if len(k)<(26 if weekly else (9 if not j else 6)):continue
            u=y[k][:,js];assert np.isfinite(u).all()
            avg=u.mean(0)
            tm=np.exp2((k-i)/half);loc=np.exp2(-np.count_nonzero(x[k]!=x[i],axis=1)/2.)
            scores=[avg,np.average(u,axis=0,weights=tm)]
            for w in [loc,tm*loc]:scores.append((w@u+4*avg)/(w.sum()+4))
            p[i][:,js]=np.stack(scores)
            z=k[np.isfinite(p[k,0,j])][-nval:];size[i,js]=len(z)
            for a in js:
                best=0
                if len(z):
                    err=np.mean((p[z,:,a]-y[z,None,a])**2,axis=0);mse[i,:,a]=err
                    if len(z)>=pre:best=np.flatnonzero(err<=err.min()+1.e-12)[0]
                sel[i,a]=best;pred[i,a]=p[i,best,a]
    return dict(h=h,x=x,n=n,p=p,scelta=sel,pred=pred,base=p[:,0],ultimo=last,nval=size,mse=mse)
def flags(m,w,mo):
    names=['B','A','C','R','D','V','regime']
    a={k:np.zeros(len(mo)-1,bool) for k in names}
    idx=np.searchsorted(mo,m['h']);assert (mo[idx]==m['h']).all()
    p,b,c,ri,rt=m['pred'].T;freq=m['base'][:,0];up=m['x'][:,5].astype(bool)
    regime=(p>=np.maximum(.75,freq)-1.e-12)&np.isfinite(p)
    for k,v in zip(names,[up&(b>.0025),up&(b>.0025)&regime,up&(c>.0025)&regime,up&(c>.0025),
                          (~up)&(rt<-.0025)&regime,up&(ri>.0025)&regime,regime]):a[k][idx]=v.astype(bool)
    yes=(w['pred'][:,0]>=w['base'][:,0]-1.e-12)&np.isfinite(w['pred'][:,0])&(w['x'][:,9]==1)
    # H crescente e migliore di I su cinque sedute viene completato nel chiamante.
    return a,yes
def run(L,B,U,area):
    audit=[];log=[]
    with np.load(L/f'{area}_nav.npz') as ctrl,np.load(B/f'{area}_nav.npz') as ref:
        days=ctrl['days'];np.testing.assert_array_equal(days,ref['days'])
        mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        for g in G:
            H,I=[ctrl[f'lungo_{g}_c1_{k}'] for k in 'HI'];T=ref[f'lungo_{g}_c1_T']
            data={}
            for weekly,tag in [(False,'m'),(True,'w')]:
                z=fit(days,H,T,I,weekly)
                for k,v in z.items():data[tag+'_'+k]=v
                h,end=calendario(days,weekly)
                y=target(H,T,I,h,end,weekly)
                v=z['ultimo'];gap=np.where(v>=0,h[:,None]-v,99999);assert gap.min()>=5
                cuts=0
                if g=='FULL':
                    for c in [36,48,72]:
                        stop=mo[c]+1
                        short=fit(days[:stop],H[:stop],T[:stop],I[:stop],weekly)
                        for k,b in short.items():np.testing.assert_array_equal(b,z[k][:len(b)])
                        cuts+=1
                audit.append(dict(area=area,gruppo=g,frequenza=tag,revisioni=len(h),emesse=np.isfinite(z['pred'][:,0]).sum(),
                    margine=gap.min(),prima=str(days[h[np.isfinite(z['pred'][:,0])][0]])[:10],tagli=cuts))
                for i,b in enumerate(h):
                    x=dict(area=area,gruppo=g,t=int(np.searchsorted(mo,b,'right')-1),h=b,giorno=str(days[b])[:10],frequenza=tag,
                           ultimo=z['ultimo'][i,0],n=z['n'][i,0],fino=end[i])
                    for j in range(y.shape[1]):
                        x.update({k+str(j):v for k,v in [('esito',y[i,j]),('p',z['pred'][i,j]),('base',z['base'][i,j]),('scelta',z['scelta'][i,j]),('validi',z['nval'][i,j])]})
                    log.append(x)
            np.savez_compressed(U/f'{area}_{g}_fit.npz',**data)
            if g=='FULL' or g.endswith('B'):print(area,g,flush=True)
    for k,d in [('audit',audit),('previsioni',log)]:pd.DataFrame(d).to_csv(U/f'{area}_{k}.csv',index=False,float_format='%.13g')
    print(area,'OK',flush=True)
if __name__=='__main__':
    L,B,U=map(Path,sys.argv[1:4]);U.mkdir(exist_ok=True,parents=True)
    for m in sys.argv[4:] or ['TR','USA','EU']:run(L,B,U,m)
