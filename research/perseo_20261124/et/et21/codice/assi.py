"""Tutte le grandezze alla chiusura s. Chi valuta l'apertura t usa s=t-1."""
import numpy as np,pandas as pd
def lag(x,k=1):
    y=np.full_like(x,np.nan,dtype=float);y[k:]=x[:-k];return y
def avg(x,w,n):
    return pd.DataFrame(x).rolling(w,min_periods=n).mean().to_numpy()
def rms(x,w,n):
    return np.sqrt(np.maximum(avg(x*x,w,n),0))
def std(x,w,n):
    return pd.DataFrame(x).rolling(w,min_periods=n).std().to_numpy()
def pendenza(l):
    # Regressione sulle sole barre presenti. Estremi necessari.
    idx=np.arange(len(l),dtype=float)[:,None]
    x=np.where(np.isfinite(l),idx,np.nan)
    mx=avg(x,21,19)
    return np.where(np.isfinite(l+lag(l,20)),(avg(x*l,21,19)-mx*avg(l,21,19))/(avg(x*x,21,19)-mx*mx),np.nan)
def kal(x,robust):
    # Modello random walk, P predetta = 0.5 R, Q=R/6, K=1/3 a regime.
    # Scala locale approssimata per limitare la correzione, non smoothing retroattivo.
    out=np.full_like(x,np.nan); state=x[0].copy()
    if robust:
        bound=2.5*np.maximum(lag(rms(x-lag(x),63,35)),.025)
    for i,xi in enumerate(x):
        valid=np.isfinite(xi); prev=np.where(np.isfinite(state),state,xi)
        e=xi-prev
        if robust:
            b=bound[i];e=np.where(np.isfinite(b),np.clip(e,-b,b),e)
        state=np.where(valid,prev+e/3,state)
        out[i]=np.where(valid,state,np.nan)
    return out
def stato(v,r,a,z=.15):
    # +++ 1, ++- 2, +-+ 3, +-- 4, --- 5, --+ 6, -+- 7, -++ 8
    good=np.isfinite(v+r+a)&(np.minimum(np.minimum(abs(v),abs(r)),abs(a))>z)
    return np.where(good,1+4*(v<0)+2*(v*r<0)+(v*a<0),0).astype('int8')
def scale(x):
    return x/np.maximum(lag(rms(x,126,60)),1.e-5)
def assi(close,full=True):
    l=np.log(np.where(close>0,close,np.nan));y=l-lag(l);v=pendenza(l)
    s=np.maximum(std(y,63,50),1.e-6);e=y-lag(v)
    def signed(e):
        tot=avg(e*e,10,8)
        return avg(e*abs(e),10,8)/np.maximum(tot,1.e-14)
    r=signed(e)
    a=(v-lag(v,5))/5;j=(a-lag(a,5))/5
    k=np.sqrt(21)/s
    axes=[v*k,r,5*a*k,25*j*k]
    norm=[scale(x) for x in axes]
    out={'N':norm,'v':v,'a':a,'j':j,'sig':s,'shock':e/lag(s)}
    if full:
        b=3*lag(s)
        out['W']=[norm[0],scale(signed(np.clip(e,-b,b))),*norm[2:]]
        out['B']=axes
        out['K']=[kal(x,False) for x in norm]
        out['H']=[kal(x,True) for x in norm]
        u=rms(e,10,8)/np.maximum(lag(rms(e,63,45)),1.e-6)-1.
        out['U']=[norm[0],scale(u)]
    return out
def pair(a,b,c,d,z):
    # angles sur trois sedutes. a,b niveaux. c,d niveaux retardés
    p=np.hypot(a,b);q=np.hypot(c,d)
    ok=(p>z)&(q>z)
    angle=np.where(ok,np.arctan2(c*b-d*a,c*a+d*b)/3,0.)
    # Phases locales de (niveau, -variation), différence bornée sans discontinuité de 2pi.
    l=a-c; m=b-d; den=np.hypot(a,l)*np.hypot(b,m)
    co=np.where(den>z*z,(a*b+l*m)/np.maximum(den,1.e-12),0.)
    si=np.where(den>z*z,(b*l-a*m)/np.maximum(den,1.e-12),0.)
    return [np.where(p>z,a/np.maximum(p,1.e-12),0.),np.where(p>z,b/np.maximum(p,1.e-12),0.),
            angle,abs(angle),co,si]
def snapshot(axes,i,j,zone=.15):
    def level(x,k):
        v=x[i-k,j];return np.where(abs(v)<=zone,0.,np.clip(v,-4,4))
    coords=[level(x,0) for x in axes]; old=[level(x,3) for x in axes]
    a,b=coords[:2];c,d=old[:2]
    base=[a,b]; z=max(zone,1.e-6)
    out={1:[a],0:base}
    cols=base+[np.sign(a*b),np.sign(c*d),b-d]+pair(a,b,c,d,z)
    out[2]=cols
    if len(axes)>2:
        e=coords[2];f=old[2]
        o=stato(a,b,e,zone);old_o=stato(c,d,f,zone)
        def onehot(o,n):return [(o==k)*1. for k in range(n+1)]
        out[-3]=[a,b,e]+onehot(o,8)
        cols=cols+[e,e-f]+onehot(o,8)+[1.*(o!=old_o),1.*((old_o==1)&(o==3)),1.*((old_o==5)&(o==7))]
        cols+=pair(a,e,c,f,z)[2:]+pair(b,e,d,f,z)[2:]
        out[3]=cols
        g=coords[3];h=old[3]; ort=np.where((o>0)&(abs(g)>zone),o+8*(g<0),0)
        out[4]=cols+[g,g-h,np.sign(e*g)]+onehot(ort,16)+pair(e,g,f,h,z)[2:]
    return {k:np.nan_to_num(np.column_stack(v),nan=0.,posinf=4.,neginf=-4.) for k,v in out.items()}
def features(A,i,j):
    n=snapshot(A['N'],i,j)
    res={'V':n[1],'VR':n[0],'Livelli3':n[-3],'D2v':n[2],'D3':n[3],'D4':n[4]}
    for key,name,zone in [('N','Zero',0.),('K','Kal',.15),('H','Rob',.15),('B','Scala1',.15)]:
        t=snapshot(A[key],i,j,zone)
        for k in [2,3,4]:res[name+str(k)]=t[k]
    u=snapshot(A['U'],i,j)
    res['VU']=u[0];res['Ampiezza']=u[2]
    res['Limitato']=snapshot(A['W'],i,j)[3]
    return res
