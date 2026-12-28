"""Solo trasformazioni dei segnali. Nessun accesso agli esiti dei conti esterni."""
import numpy as np,pandas as pd
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning,message='.*(All-NaN|Mean of empty|Degrees of freedom).*')
bits='CRGF'
grid=[''.join(k for j,k in enumerate(bits) if i>>j&1) for i in range(16)]
grid[0]='BP';grid[15]='DIRETTA';grid[8]='FERMO'
other='CODA RECUP GRADI TUTTE META LOCALE SCAMBI UNICA'.split()
selectors=['SELETTORE','PRUDENTE','MODULI']
names=grid+other+selectors
scenes='vigilia ritardo vol10 cap_rit vol1'.split()
def maskplan(z,tag):
    a=tuple(z[tag+'_'+j] for j in ('ids','w','mode','br','cap','shock'))
    n=len(z['dates'])
    return (*a,np.ones(n),np.zeros(n,int))
def segnali(z,market,end):
    r,l,o=market
    base=maskplan(z,'BP')
    ids,wt,mode,br,cp,shock=base[:6]
    dates=pd.DatetimeIndex(z['dates']);init=z['mo'][27];n=len(dates)
    keep=z['keep'];cash=len(keep)
    D=np.arange(init,end);aids=np.minimum(ids,cash-1)
    change=np.r_[True,np.any(ids[1:]!=ids[:-1],1)]
    week=np.r_[True,np.diff(dates.isocalendar().week.to_numpy(int))!=0]
    ix=D[week[D]|change[D]|(D==init)]
    ii=ix+o
    hist=r[ii[:,None,None]-np.arange(21,0,-1)[None,:,None],aids[ix,None,:]]
    norm=wt[ix]/np.maximum(wt[ix].sum(1,keepdims=True),1.e-12)
    rr=np.where(norm[:,None,:]>0,hist*norm[:,None,:],0).sum(2)
    ok=np.isfinite(rr).sum(1)>=14
    down=np.where(ok,np.sqrt(252*np.nanmean(np.minimum(rr,0)**2,axis=1)),np.nan)
    vol=np.where(ok,np.nanstd(rr,axis=1,ddof=1)*np.sqrt(252),np.nan)
    p21=np.nansum(np.log1p(rr),1)
    p5=np.where(np.isfinite(rr[:,-5:]).all(1),np.sum(np.log1p(rr[:,-5:]),1),np.nan)
    t=D+o-1
    ret=l[t[:,None],aids[D]]-l[t[:,None]-5,aids[D]]
    pnl=l[t][:,keep]-l[t-5][:,keep]
    breadth=np.full(n,np.nan)
    breadth[D]=np.nanmean(np.where(np.isfinite(pnl),pnl>0,np.nan),axis=1)
    weak=np.zeros((n,2),bool);weak[D]=(ret<0)&(ids[D]<cash)
    def forward(data,ini=False):
        y=np.full(n,ini,dtype=data.dtype)
        y[D]=data[np.searchsorted(ix,D,side='right')-1]
        return y
    def adaptive(v,threshold):
        v0=pd.Series(v,index=ix).reindex(range(n)).shift(1).rolling(252,min_periods=20).quantile(.75)
        return np.maximum(v0.fillna(threshold).to_numpy()[ix],threshold)
    c_gate=(p5<0)|(breadth[ix]<.4)
    r_gate=p21>0
    co=forward(down>.2);c=forward((down>.2)&c_gate);rec=forward((vol>.30)&r_gate&ok)
    cl=forward((down>adaptive(down,.20))&c_gate);rl=forward((vol>adaptive(vol,.30))&r_gate&ok)
    g=weak|(breadth[:,None]<.40)
    def align(x):
        return ((ids[1:,:,None]==ids[:-1,None,:])*x[:-1,None,:]).sum(2)
    hold=wt.copy()
    for i in D[1:]:
        a=wt[i]>0;b=hold[i-1]>0
        if abs(wt[i].sum()-hold[i-1].sum())<=1.e-10 and sorted(ids[i,a])==sorted(ids[i-1,b]):
            hold[i]=((ids[i,:,None]==ids[i-1,None,:])*hold[i-1,None,:]).sum(1)
    def increments(x):
        return np.maximum(x-np.vstack([np.zeros((1,2)),align(x)]),0.)
    inc=increments(wt);hinc=increments(hold)
    def modify(code,cf=c,rf=rec,gf=g,power=1.):
        x,inc0=(hold,hinc) if code&8 else (wt,inc)
        y=x-.5*power*gf*inc0 if code&4 else x
        cap=np.minimum(cp,1.-.2*power*cf) if code&1 else cp
        flag=rf if code&2 else np.zeros(n,bool)
        return (ids,y,mode,br,cap,shock,1.-.15*power*flag,-flag.astype(int))
    book={k:modify(i) for i,k in enumerate(grid)}
    all_on=np.ones(n,bool)
    adjust=change|np.r_[True,np.any(np.abs(hold[1:]-hold[:-1])>1.e-12,1)]
    adjust[init]=True
    latched=c[np.maximum.accumulate(np.arange(n)*adjust)]
    book.update(CODA=modify(1,cf=co),RECUP=modify(2,rf=all_on),GRADI=modify(4,gf=True),
        TUTTE=modify(15,cf=co,rf=all_on,gf=True),META=modify(15,power=.5),
        LOCALE=modify(15,cf=cl,rf=rl,gf=weak),SCAMBI=modify(15,cf=latched),UNICA=maskplan(z,'R'))
    flags=np.column_stack([book['DIRETTA'][4]+1.e-12<cp,rec,(g&(hinc>1e-10)).any(1),(abs(hold-wt)>1.e-10).any(1)])
    why=np.column_stack([forward(down,np.nan),forward(vol,np.nan),forward(p5,np.nan),forward(p21,np.nan),breadth,weak,forward(breadth[ix],np.nan)])
    for k,item in book.items():
        assert np.r_[keep,True,True][item[0][D]].all()
        assert (item[1][D]>=-1.e-10).all() and (item[1][D].sum(1)<=1+1.e-10).all()
        assert (item[4][D]<=1.00000001).all()
    return book,flags,why
def scegli(v,months,years):
    assert months[0]==0 and months[-1]+1==v.shape[-1] and len(months)==19
    def loss(a):return 1.-a/np.maximum.accumulate(a,axis=-1)
    path=loss(v);dd=path.max(-1)
    half=np.mean([loss(v[...,months[i]:months[i+6]+1]).max(-1) for i in [0,6,12]],0)
    risk=.5*dd+.25*np.sqrt((path**2).mean(-1))+.25*half
    rate=np.log(v[...,-1]/v[...,0])/years
    r=(risk[0]-risk).mean(1);g=rate-rate[0];d=dd[0]-dd
    s=r+.25*np.clip(g.mean(1),-.02,.02)
    a=np.where((g.mean(1)>=-.01)&(r>0)&(d.min(1)>=-.02)&(s>.003),s,0)
    b=np.where((g.min(1)>=0)&(r>0)&(d.min(1)>=0)&(s>.005),s,0)
    mix=0;mg=[]
    for bit in (1,2,4,8):
        i=np.array([j for j in range(16) if not j&bit])
        u=np.median((rate[i+bit]-rate[i]).mean(1))
        t=np.median((risk[i]-risk[i+bit]).mean(1))
        if min(u,t)>=0 and max(u,t)>.001:mix+=bit
        mg.extend([u,t])
    if g[mix].mean()<0 or d[mix].min()<-.01:mix=0
    return np.array([a.argmax(),b.argmax(),mix]),np.c_[g,d,r,s,a,b],np.array(mg)
def annida(iv,mo,dates,book):
    init=mo[27];sel=[];score=[];marg=[];st=mo[48];end=mo[82]
    assert iv.shape==(16,2,mo[80]-init+1)
    for i in range(48,82):
        a,b=mo[i-19],mo[i-1]
        assert mo[i]-b>=18 and b<=mo[80]
        choice,s,mg=scegli(iv[:,:,a-init:b-init+1].copy(),mo[i-19:i]-a,(dates[b]-dates[a]).days/365.2425)
        sel.append(choice);score.append(s);marg.append(mg)
    sel=np.asarray(sel)
    idx=np.zeros((len(dates),3),int);idx[st:end]=np.repeat(sel,np.diff(mo[48:83]),axis=0)
    for h,k in enumerate(selectors):
        book[k]=tuple(np.array([book[name][j] for name in grid])[idx[:,h],np.arange(len(dates))] for j in range(8))
    return dict(sel=sel,score=score,marg=marg)
