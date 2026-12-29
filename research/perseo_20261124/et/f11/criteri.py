"""F09. Su ogni conto, la prima osservazione del mese successivo chiude il precedente."""
import numpy as np
G=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
S={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50)}
def eta(v):
    k=np.arange(len(v))
    return k-np.maximum.accumulate(np.where(v>=np.maximum.accumulate(v),k,0))
def utilita(v,h,mo):
    a,b=mo[:-1],mo[1:]
    y=np.log(v[b]/v[a]);r=np.log(h[b]/h[a])
    divario=np.where(h[b]/h[a]>=1.1,np.maximum(0.,r-y),0.)
    return y+.5*np.minimum(0.,y)-.01*(eta(v)[b]>=63)-divario
def tempo(j):
    w=np.exp2((j-j[-1])/12.)
    return .5/len(j)+.5*w/w.sum()
def mature(t,mo,h,start=0):
    j=np.arange(start,t,dtype=int)
    return j[mo[j+1]+5<=h]
