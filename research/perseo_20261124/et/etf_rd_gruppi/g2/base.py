"""Interfaccia congelata G1. Tutti gli indici sono interi locali per area."""
import sys
sys.path.insert(0,'g1')
from analisi import read,parts,groups,P,simband
from dati import data,panel
from pathlib import Path
import numpy as np,pandas as pd
assert __debug__
Q=Path('g2priv'); Q.mkdir(exist_ok=True)
scs=['c1','c2','s1','s2']
def save(rows,name):
    pd.DataFrame(rows).to_csv('g2/'+name+'.csv',index=False,float_format='%.10g')
def links(m,g):
    path=P/f'{m}_{g}_links.npz'
    with np.load(path) as a:
        if 'ids' in a:return dict(a)
        with np.load('check1'/path) as b:
            np.testing.assert_array_equal(a['labels'],b['labels'])
            return dict(b)
def incumbent(e,h):
    with np.load(P/'rep/r13/TR_ordini.npz') as z:o=z['lungo_FULL_c1_Z']
    pos=np.zeros_like(e['op'])
    np.add.at(pos,(o['day'],o['id']),o['qty'])
    pos=pos.cumsum(0)[h-1]
    assert pos.min()>=0
    pos[:,int(e['bm'])]=0
    a=(pos*e['op'][h-1]).argmax(1)
    return a,pos[np.arange(len(h)),a]
def setup(m,g,d,e,f,raw,turn):
    X=d['X'];hh=d['h'];k=d['K'];p=d['pred0']
    valid=np.arange(12)[None,:]<k[:,None]
    def best(x):return np.where(valid,x,-np.inf).argmax(1)
    mom=best(X[:,:,3]);rep=X[:,:,31].astype(int)
    old=np.roll(rep[np.arange(len(hh)),mom],1)
    ar=links(m,g);lab=ar['labels'];ids=ar['ids']
    prev=lab[np.arange(len(hh)),f[old]]
    repl=(prev<0)|(np.roll(k,1)==0)|~e['ok'][hh-1,old]
    old=np.where(repl,rep[np.arange(len(hh)),mom],old);prev=np.where(repl,mom,prev)
    u=np.flatnonzero(d['use0']&(hh+7<len(e['days'])))
    h=hh[u];j=np.arange(len(h));C=best(p[:,:,1])[u];B=best(p[:,:,0])[u]
    out={'u':u,'h':h,'a':old[u],'cur':prev[u],'G':C,'B':B,'L':rep[u,C],'BL':rep[u,B],'repl':repl[u]}
    assert (prev[u]>=0).all()
    def reps(i,c):
        sel=ids[i,lab[i]==c];t=hh[i]
        assert len(sel)==X[i,c,32] and (sel>=0).all()
        r=raw[t-65:t-5,sel]
        adv=turn[t-25:t-5,sel].mean(0)
        err=((r-r.mean(1,keepdims=True))**2).mean(0)
        # Scarto dal resto = scarto dal centro per n/(n-1), identico ordinamento.
        assert np.isfinite(err).all()
        price=e['op'][t-1,sel]
        liquid=rep[i,c]
        assert adv[sel==liquid][0]>=adv.max()*(1-1.e-10)
        keep=(adv>=np.partition(adv,len(sel)//2)[len(sel)//2])&(price<=9500)&(e['med'][t,sel]*price>=95000)
        return sel[err.argmin()],sel[np.where(keep,err,np.inf).argmin()] if keep.any() else liquid,int(not keep.any())
    res=np.array([reps(i,c) for i,c in zip(u,C)])
    out['C'],out['D'],out['rip']=res.T
    out['BD']=np.array([out['D'][v] if b==C[v] else reps(i,b)[1] for v,(i,b) in enumerate(zip(u,B))])
    if m=='TR' and g=='FULL':
        z,q=incumbent(e,h)
        out.update(z=z,nz=q,cz=lab[u,f[z]])
    return out
def feature(e,d,o,raw,a,c,b):
    h=o['h'];u=o['u'];i=np.arange(len(h));dest=o['G']
    def hist(j):return raw[h[:,None]+np.arange(-60,0),j[:,None]]
    ind=hist(np.full_like(a,int(e['bm'])))
    def factors(t,k):
        x=d['X'][u,k];r=hist(t)
        z=r-r.mean(1,keepdims=True)
        s=d['pred0'][u,k];m=e['op'][h-1,t]*e['med'][h,t]
        return np.c_[s,x[:,[1,3,4,8]],r[:,-5:].sum(1),r[:,-21:].sum(1),r.std(1),
          (r-ind).std(1),(z*ind).mean(1),np.log1p(m),r[:,-5:].sum(1)-r[:,-10:-5].sum(1)]
    H=factors(a,c);N=factors(b,dest)
    V=np.c_[H,N,N[:,1]-H[:,1],(hist(a)-hist(b)).std(1),ind.std(1),ind[:,-5:].sum(1)]
    return H,N,V
def risk(e,raw,h,a,b):
    def one(j,off):return raw[(h[:,None]+off).clip(max=len(raw)-1),j[:,None]]*1e4
    def series(off):
        x=one(a,off);y=one(b,off);z=one(np.full_like(a,int(e['bm'])),off)
        return (y.var(1)-x.var(1))*.25,((y+z).var(1)-(x+z).var(1))*.25
    pred,full=series(np.arange(-60,0))
    _,obs=series(np.arange(2,23))
    obs[h+22>=len(raw)]=np.nan
    return np.c_[pred,full,obs]
def econ(e,d,o,div,a,c,b,choice,units,mask):
    h=o['h'];u=o['u'];op=e['op'];med=e['med'];ok=e['ok'];vol=e['vol']
    b=np.where(c==choice,a,b)
    want=mask&(a!=b)&(units>0)
    P0=op[h-1,a];P1=op[h-1,b]
    out=dict(want=want,b=b)
    Y=d['Y'];N=d['X'][u,choice,32]
    for sc in scs:
        rate,cap=(.0015,.1) if sc[0]=='c' else (.003,.01)
        lag=int(sc[1]);t0=h+lag;t1=t0+5
        sell=op[t0,a];new=op[t0,b]
        v0=op[t1,a]+div[t1,a]-div[t0,a]
        v1=op[t1,b]+div[t1,b]-div[t0,b]
        count=np.maximum(0,np.floor((units*P0*(1-rate)-2)/(P1*1.02*(1+rate))))
        paid=2+rate*(sell*units+new*count)
        good=ok[t0,a]&ok[t0,b]&(new<=1.02*e['pc'][t0,b])&(count>0)&(units*sell>=count*new+paid)
        capacity=(units<=np.minimum(vol[t0,a],med[t0,a])*cap)&(count<=np.minimum(vol[t0,b],med[t0,b])*cap)
        missing=~(ok[t1,a]&ok[t1,b]);trade=want&good&capacity&~missing
        pnl=np.where(trade,count*(v1-new)-units*(v0-sell)-paid,0.)
        costs=np.where(trade,paid,0.)
        avail=ok[t0,a]&ok[t0,b]&~missing
        ra=(v0/sell-1)*1e4;rb=(v1/new-1)*1e4
        y=Y[u,choice,lag-1]*1e4;inc=Y[u,c,lag-1]*1e4
        mean=Y[u,:,lag-1].sum(1)*1e4/d['K'][u]
        err=np.abs(rb-y)*N/(N-1)
        # Incumbent and destination are measured independently of fill. No target on unavailable pair.
        exit0=np.where(avail,mean-ra,np.nan);enter=np.where(avail,rb-mean,np.nan)
        delta=np.where(avail,rb-ra,0)
        back=np.where(avail,inc-ra,0);newerr=np.where(avail,rb-y,0)
        pieces=np.c_[mean-inc,y-mean,back,newerr,np.where(avail,0,inc-y),np.where(trade,0,-delta),
                     pnl+costs-np.where(trade,delta,0),-costs]
        pieces[~want]=0
        np.testing.assert_allclose(pieces.sum(1),pnl,rtol=0,atol=1.e-8)
        out[sc]=dict(pnl=pnl,cost=costs,trade=trade,avail=avail,err=err,pieces=pieces,
            cap=want&good&~capacity,absent=want&good&capacity&missing,exit=exit0,enter=enter)
    return out
