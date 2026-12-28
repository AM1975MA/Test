"""W29. Generazione causale e conti indipendenti. Avviare dalla directory superiore."""
from prepara import *
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning,message='.*(All-NaN|Mean of empty|Degrees of freedom).*')
def motore(t):
    old='k+(4 if deep else 2),k+(7 if deep else 4)'
    assert t.count(old)==1
    e=dict(conto.__dict__,market_volume=CAP.market_volume)
    exec(t.replace(old,'k+(4 if deep else 2)+dist.shift[h],k+(7 if deep else 4)+dist.shift[h]'),e)
    return e['simula']
normal=motore(src.replace('for i in (0,1):','for i in range(ids.shape[1]):'))
prev=motore(VG.text)
limited=motore(CAP.head+CAP.tail)
exec(inspect.getsource(banda).replace('def banda','def banda10').replace('.05+1e-12','.10+1e-12'))
class Distance(A.Dist):
    def __init__(self,m,br,mult,shift):
        super().__init__(m,br)
        self.mult=mult;self.shift=shift
    def __getitem__(self,k):
        h,j=k
        if isinstance(h,(int,np.integer)):
            return min(.12,(self.val[h,j] if self.br[h] else .055)*self.mult[h])
        return np.minimum(.12,np.where(self.br[h],self.val[h,j],.055)*self.mult[h])
def account(m,plan,start,end,sc,inside=False,verify=True):
    ids,wt,mode,br,cp,shock,mult,shift=plan
    dist=Distance(m,br,mult,shift)
    lag=int(sc in ['ritardo','vol1']);bps,slip=(30,50) if sc=='vol1' else (15,10)
    part={'vol1':.01,'vol10':.1}.get(sc,0.)
    engine=limited if part else prev if inside else normal
    v,f,lim=engine(m,ids,wt,mode,dist,cp,start,end,lag,bps,slip,1,part,shock)
    er=0.
    if verify:
        if part:er=CAP.check(m,start,end,v,f,dist,lag,bps,slip,part)
        else:er,_=C.check(m,start,end,v,f,dist,1,lag,bps,slip,0.,m=='TR')
    return v,f,er
def plan(z,tag):
    a=tuple(z[tag+'_'+j] for j in A.fields)
    if tag=='BANDA':a=banda10(a,z['mo'][27])
    n=len(z['dates'])
    def fill(t,v):return np.pad(t,((0,0),(0,2)),constant_values=v)
    return (fill(a[0],len(z['keep'])),fill(a[1],0.),*a[2:],np.ones(n),np.zeros(n,int))
def diffs(a):return np.any(a[1:]!=a[:-1],axis=1)
def prices(m):
    r,l,_,o=C.pre(m)
    days=pd.DatetimeIndex(conto.carica(m)['dates'])
    with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as raw:
        assert np.array_equal(pd.DatetimeIndex(raw['dates'])[o:o+len(days)],days)
    op=conto.griglia(m,m=='TR')[0]
    tv=op[:,:l.shape[1]]*CAP.market_volume[m][:,:l.shape[1]]
    tv[~(tv>0)]=np.nan
    return np.expm1(r),l,o,tv
def recipes(z,market,shadow,end):
    r,l,o,tv=market
    dates=pd.DatetimeIndex(z['dates']);mo=z['mo'];init=mo[27];n=len(dates)
    keep=z['keep'];cash=len(keep)
    B=plan(z,'BP');R=plan(z,'R')
    ids,wt=B[0][:,:2],B[1][:,:2]
    book={'BP':B,'R':R,'RANG':plan(z,'RANG'),'BANDA':plan(z,'BANDA'),'VOTO':plan(z,'VOTO')}
    def alt(tag,base=B,ids4=None,weights=None,factor=None,mul=1.,shift=0):
        a,b,c,d,e,f,_,_=base
        if weights is not None:
            b=b.copy();b[:,:weights.shape[1]]=weights
        if factor is not None:e=np.minimum(e,factor)
        book[tag]=(a if ids4 is None else ids4,b,c,d,e,f,np.full(n,mul),np.full(n,shift,int))
    alt('RIDGE',ids4=np.c_[ids,R[0][:,:2]],weights=np.c_[.8*wt,.2*R[1][:,:2]])
    third=z['third'];t=.15*(third<cash)
    alt('TERZO',ids4=np.c_[ids,third,B[0][:,3]],weights=np.c_[wt*(1-t[:,None]),t*wt.sum(1)])
    total=wt.sum(1)
    two=(wt>0).all(1)&(ids<cash).all(1)
    pari=np.where(two[:,None],.5*wt+.25*total[:,None],wt)
    alt('PARI',weights=pari)
    D=np.arange(init,end);change=np.r_[True,diffs(ids)]
    def marks(mask):
        ix=D[mask[D]|(D==init)]
        return ix,np.searchsorted(ix,D,side='right')-1
    week=np.r_[True,np.diff(dates.isocalendar().week.to_numpy(int))!=0]
    month=np.isin(np.arange(n),mo)
    def hist(ix):
        s=np.minimum(ids[ix],cash-1)
        h=ix+o
        a=r[h[:,None,None]-np.arange(63,0,-1)[None,:,None],s[:,None,:]]
        return np.where((ids[ix]<cash)[:,None,:],a,np.nan)
    ix,idx=marks(change|month|np.r_[True,diffs(wt)])
    a=hist(ix)
    iv=1/np.maximum(np.nanstd(a,axis=1,ddof=1),1e-8)
    iv/=iv.sum(1,keepdims=True)
    good=two[ix]&(np.isfinite(a).sum(1)>=42).all(1)
    inv=wt.copy()
    inv[D]=np.where(good[idx,None],.5*wt[D]+.5*total[D,None]*iv[idx],wt[D])
    alt('INV',weights=inv)
    ix,idx=marks(week|change)
    a=hist(ix);h=ix+o;s=np.minimum(ids[ix],cash-1)
    wi=wt[ix]/np.maximum(total[ix,None],1.e-12)
    rr=np.where(wi[:,None,:]>0,a*wi[:,None,:],0).sum(2)
    ok=np.isfinite(rr).sum(1)>=42
    tail=rr[:,-21:];ok21=np.isfinite(tail).sum(1)>=14
    common=np.isfinite(a).all(2)
    both=np.where(common[:,:,None],a,np.nan)
    dm=both-np.nanmean(both,axis=1,keepdims=True)
    corr=np.nansum(dm.prod(2),axis=1)/np.maximum(1e-20,np.sqrt(np.nansum(dm**2,axis=1).prod(1)))
    def cut(flag,size=.2,ii=idx):
        y=np.ones((n,)+flag.shape[1:])
        y[D]-=size*flag[ii]
        return y
    co=cut((corr>=.80)&two[ix]&(common.sum(1)>=42)&ok21&(np.nansum(np.log1p(tail),1)<0))
    vo=cut(ok&(np.nanstd(rr,axis=1,ddof=1)*np.sqrt(252)>.30))
    cd=cut(ok21&(np.sqrt(252*np.nanmean(np.minimum(tail,0)**2,axis=1))>.20))
    for k,f in [('CORR',co),('VOLA',vo),('CODA',cd)]:alt(k,factor=f)
    def past(t):return l[h[:,None]-1-t,s]
    r21=past(0)-past(21);r63=past(0)-past(63)
    hi=np.nanmax(l[h[:,None,None]-np.arange(1,22)[None,:,None],s[:,None,:]],axis=1)
    liq=np.nanmedian(tv[ix[:,None,None]-np.arange(1,21)[None,:,None],s[:,None,:]],axis=1)
    alt('TREND',weights=wt*cut((r21<0)&(r63<0),.3))
    alt('PROFIT',weights=wt*cut((r63>np.log(1.15))&(past(0)-hi<=np.log(.95)),.3))
    alt('LIQ',weights=wt*cut(liq<100000,.25))
    j,jj=marks(week)
    ret=lambda t:(l[j+o-1]-l[j+o-1-t])[:,keep]
    a=ret(21)
    breadth=(a>0).sum(1)/np.maximum(1,np.isfinite(a).sum(1))
    me=cut((breadth<.35)&(np.nanmedian(ret(5),axis=1)<0),.25,jj)
    alt('MERC',factor=me)
    defense=np.minimum.reduce([me,cd,co])
    alt('DIFESA',factor=defense);alt('DIVERS',base=book['PARI'],factor=co)
    alt('MISTO',base=book['RIDGE'],factor=defense)
    v=shadow[:end-init];assert len(v)==len(D)
    dd=1-v/np.maximum.accumulate(v)
    steps=np.arange(len(v))+1
    active=np.maximum.accumulate(steps*(dd>=.10))>np.maximum.accumulate(steps*(dd<.06))
    c=np.ones(n);c[D[1:]]=1-.2*active[:-1];alt('CALO',factor=c)
    sd=pd.Series(v).pct_change().rolling(21).std().to_numpy()*np.sqrt(252)
    shock=(v<=.95*np.roll(v,5))&(sd>.25)
    hit=steps-np.maximum.accumulate(np.where(shock,steps,-100))<5
    c=np.ones(n);c[D[1:]]=1-.3*hit[:-1];alt('STRESS',factor=c)
    alt('STOP',mul=.85);alt('LARGO',mul=1.15);alt('RIENTRO',shift=1)
    alt('RAPIDO',shift=-1);alt('RECUP',mul=.85,shift=-1)
    before=np.zeros_like(wt)
    before[1:]=((ids[1:,:,None]==ids[:-1,None,:])*wt[:-1,None,:]).sum(2)
    alt('GRADI',weights=wt-.5*np.maximum(wt-before,0))
    assert set(book)==set(fixed+['R'])
    for item in book.values():
        assert np.r_[keep,True,True][item[0][D]].all()
        assert (item[1][D]>=0).all() and (item[1][D].sum(1)<=1+1e-9).all()
    return book
def depth(x):
    return 1-x/np.maximum.accumulate(x,axis=-1)
def choose(path,bounds,years):
    assert bounds[0]==0 and bounds[-1]==path.shape[-1]-1 and len(bounds)==19
    dd=depth(path)
    worst=dd.max(-1)
    periods=np.mean([depth(path[...,bounds[j]:bounds[j+6]+1]).max(-1) for j in (0,6,12)],0)
    risk=.50*worst+.25*np.sqrt((dd**2).mean(-1))+.25*periods
    log=np.log(path[...,-1]/path[...,0])/years
    r=(risk[0]-risk).mean(1);g=log-log[0];d=worst[0]-worst
    score=r+.25*np.clip(g.mean(1),-.02,.02)
    a=np.where((g.mean(1)>=-.01)&(r>0)&(d.min(1)>=-.02)&(score>.003),score,0)
    b=np.where((g.min(1)>=0)&(r>0)&(d.min(1)>=0)&(score>.005),score,0)
    return (a.argmax(),b.argmax()),np.c_[g,d,r,score,a,b]
def calc(g):
    results=[]
    for m in M:
        with np.load(q23/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
        with np.load(p29/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        mo=z['mo'];init,st,last,end=mo[[27,48,80,82]]
        dates=pd.DatetimeIndex(z['dates'])
        shadow=account(m,plan(z,'BP'),init,end,'base',True)[0]
        book=recipes(z,bank[m],shadow,end)
        data={'shadow':shadow}
        iv=np.empty((len(fixed),2,last-init+1))
        err=0.;nins=0
        for j,k in enumerate(fixed):
            for si,sc in enumerate(scenes[:2]):
                v,f,e=account(m,book[k],init,last,sc,True)
                iv[j,si]=v;err=max(err,e);nins+=len(f)
                assert z['keep'][f['id']].all()
        same(iv[0,0],shadow[:last-init+1])
        choices=[];scores=[];ix=np.zeros((len(dates),2),int);gap=1000
        rng=np.random.default_rng(20261228)
        test=iv.copy()
        for i in range(48,82):
            a,b=mo[i-19],mo[i-1]
            gap=min(gap,mo[i]-b);assert gap>=18
            args=(mo[i-19:i]-a,(dates[b]-dates[a]).days/365.2425)
            y=iv[:,:,a-init:b-init+1].copy()
            choice,score=choose(y,*args)
            # Perturbazione casuale delle osservazioni oltre il termine.
            test[:,:,:b-init+1]=iv[:,:,:b-init+1]
            test[:,:,b-init+1:]=rng.uniform(1,1e6,test[:,:,b-init+1:].shape)
            ch,sc=choose(test[:,:,a-init:b-init+1],*args)
            same(choice,ch);same(score,sc)
            choices.append(choice);scores.append(score)
            ix[mo[i]:mo[i+1]]=choice
        data.update(iv=iv,scores=np.array(scores),choices=np.array(choices))
        for t,k in enumerate(['N','NC']):
            book[k]=tuple(np.array([book[name][j] for name in fixed])[ix[:,t],np.arange(len(dates))] for j in range(8))
        # Verifica supplementare dei segnali troncati e delle esecuzioni.
        cut=mo[60 if g.endswith('A') else 72]
        rr,ll,o,tv=bank[m]
        trunc={k:v.copy() for k,v in z.items()}
        for key,x in trunc.items():
            if key not in ('mo','keep','dates'):x[cut:]=0
        prefix=recipes(trunc,(rr[:o+cut-1],ll[:o+cut-1],o,tv[:cut-1]),shadow[:cut-init],cut)
        for k,pl in prefix.items():
            for a,b in zip(pl,book[k]):same(a[init:cut],b[init:cut])
        paths=np.empty((len(labels),len(scenes),end-st+1))
        norders=0
        with np.load(out/f'est_{g}_{m}.npz') as ar,np.load(out/f'cap_{g}_{m}.npz') as cap,np.load(out/f'{g}_{m}.npz') as parent:
            for j,k in enumerate(labels):
                for si,sc in enumerate(scenes):
                    v,f,e=account(m,book[k],st,end,sc)
                    assert z['keep'][f['id']].all()
                    if k in ('BP','R'):
                        ref=(parent if k=='R' else ar) if si<2 else cap
                        key=k+'_'+['base','ritardo','base','severo'][si]
                        same(v,ref[key]);same(f,ref[key+'_ord'])
                    if si==0 and (g=='FULL' or k in ('N','NC','BP')):
                        short=tuple(x.copy() for x in book[k])
                        for x in short:x[cut:]=0
                        v0,f0,_=account(m,short,st,cut,'base')
                        same(v0,v[:cut-st+1]);same(f0,f[f['day']<cut])
                    norders+=len(f);err=max(err,e)
                    paths[j,si]=v;data[k+'_'+sc]=f
        data['v']=paths
        data['changes']=np.array([np.logical_or.reduce([np.any((a[st:end]!=b[st:end]).reshape(end-st,-1),1) for a,b in zip(book[k],book['BP'])]).sum() for k in labels])
        np.savez_compressed(p29/f'run_{g}_{m}.npz',**data)
        results.append([g,m,gap,err,nins,norders,cut-st])
    print(g,flush=True)
    return results
if __name__=='__main__':
    setup_market()
    bank={m:prices(m) for m in M}
    if len(sys.argv)>1:calc(sys.argv[1])
    else:
        items=pool(calc)
        a=pd.DataFrame(sum(items,[]),columns='gruppo area distacco errore ord_int ord_est prefisso'.split())
        a.to_csv(p29/'conti.csv',index=False)
        print(a.distacco.min(),a.errore.max(),a.ord_int.sum(),a.ord_est.sum())
