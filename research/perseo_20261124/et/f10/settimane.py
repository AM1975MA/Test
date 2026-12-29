"""F10. Stima settimanale su percorsi interni congelati e misure successive separate."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from criteri import G,eta
assert __debug__
P,U=map(Path,sys.argv[1:3])
U.mkdir(exist_ok=True,parents=True)
def stimare(days,hv,iv):
    t=pd.DatetimeIndex(days)
    first=np.flatnonzero(~t.to_period('W-SUN').duplicated())
    h=first[(first>=64)&(first<len(t)-1)];v=h-1
    x=np.log(hv);y=np.log(iv);s=x-y
    def d(z,j):return z[v]-z[v-j]
    st=np.stack([d(x,5)>0,d(x,21)>0,d(s,5)>0,d(s,21)>0,d(s,63)>0,
          d(s,5)>s[v-5]-s[v-10],d(y,63)>0,eta(hv)[v]>=63],axis=1).astype(int)
    # Ogni coorte viene ammessa solo dopo l'orizzonte più lungo e cinque sedute.
    matured=(h[None,:]+27<=h[:,None]);n=matured.sum(1)
    nmax=n[-1]
    ids=h[:nmax]+1
    def pos(j):return (x[ids+j]>x[ids])&(s[ids+j]>s[ids])
    hist=np.c_[pos(5),pos(5)&pos(10),hv[ids+21]/hv[ids]>=1.1].astype(float)
    hist=np.pad(hist,((0,len(h)-nmax),(0,0)))
    # La moltiplicazione triangolare limita gli esiti e la distanza alle sole righe mature.
    dist=st.sum(1)[:,None]+st.sum(1)[None,:]-2*(st@st.T)
    w=matured*np.exp2((-dist).astype(float))
    assert np.allclose(np.triu(w),0)
    p=np.full((len(h),3),np.nan);f=p.copy()
    valid=n>=26
    f[valid]=(matured[valid]@hist)/n[valid,None]
    p[valid]=((w[valid]@hist)+4*f[valid])/(w[valid].sum(1)[:,None]+4)
    can=valid&(st[:,0]>0)&(st[:,2]>0)
    # Con potenze di due si possono gestire le soglie come rapporti fra interi esatti.
    m0=(w*256).astype(np.int64)
    hits=(matured@hist).astype(np.int64)
    num=(m0@hist).astype(np.int64)*n[:,None]+1024*hits
    den=(m0.sum(1)+1024)
    yes=can&(num[:,0]>hits[:,0]*den)&(2*num[:,1]>=num[:,0])
    extra=can&(hits[:,2]>0)&(2*num[:,2]>3*hits[:,2]*den)
    last=np.where(n,h[np.maximum(0,n-1)]+22,-1)
    assert np.all(h[n>0]-last[n>0]>=5)
    frame=pd.DataFrame(dict(h=h,giorno=t[h].strftime('%Y-%m-%d'),n=n,ultimo=last,segnale=yes.astype(int),extra=extra.astype(int)))
    for i,k in enumerate('abc'):frame['p'+k]=p[:,i];frame['f'+k]=f[:,i]
    for i in range(8):frame['x'+str(i)]=st[:,i]
    return frame
def run(m):
    rows=[];cuts=[]
    with np.load(P/f'{m}_nav.npz') as prev:
        days=prev['days']
        mo=np.flatnonzero(~pd.DatetimeIndex(days).to_period('M').duplicated())
        for g in G:
            hv=prev[f'lungo_{g}_c1_H'];iv=prev[f'lungo_{g}_c1_I']
            f=stimare(days,hv,iv)
            for t in (36,48,72):
                b=mo[t]
                a=stimare(days[:b+1],hv[:b+1],iv[:b+1])
                pd.testing.assert_frame_equal(a,f.iloc[:len(a)],atol=2e-14,rtol=0.)
                cuts.append(dict(area=m,gruppo=g,taglio=t,revisioni=len(a),errori=0))
            # Solo per valutare le previsioni dopo le verifiche di prefisso.
            h=f.h.to_numpy();ix=h+22<len(days);a=h[ix]+1
            X=np.log(hv);D=X-np.log(iv)
            rise=lambda n: (X[a+n]>X[a])&(D[a+n]>D[a])
            for k,y in zip('abc',[rise(5),rise(5)&rise(10),hv[a+21]/hv[a]>=1.1]):
                f[k]=np.nan;f.loc[ix,k]=y.astype(float)
            f.insert(0,'gruppo',g);f.insert(0,'area',m)
            rows.append(f)
    df=pd.concat(rows,ignore_index=True)
    df.to_csv(U/f'{m}_settimane.csv',index=False,float_format='%.16g')
    pd.DataFrame(cuts).to_csv(U/f'{m}_prefissi.csv',index=False)
    print(m,len(df),df.pa.count(),flush=True)
for m in sys.argv[3:] or ['TR','USA','EU']:run(m)
