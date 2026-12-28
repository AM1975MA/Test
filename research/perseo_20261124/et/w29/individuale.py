"""W29B. Esperimento successivo sui medesimi dati. Identiche selezioni temporali."""
import calcolo29 as ca
from calcolo29 import *
fixed='BP RISCHIO ECCESSO FRENO SCUDO FERMO SPESE NETTO'.split()
labels=fixed+['NB']
def spese(t):
    old='            pending.clear()' if 'pending.clear()' in t else '            if intere:\n                # A parità'
    assert t.count(old)==1
    return motore(t.replace(old,'''            if dist.save[h]:
                prev=cash+sum(num*pc[k,j] for j,num in pos.items())
                for j,num in pos.items():
                    if target.get(j,0)>0 and abs(target[j]-num)*pc[k,j]<.02*prev:
                        target[j]=num
'''+old))
normal=spese(src.replace('for i in (0,1):','for i in range(ids.shape[1]):'))
prev=spese(VG.text)
limited=spese(CAP.head+CAP.tail)
class Distance(A.Dist):
    def __init__(self,m,br,mult,shift):
        super().__init__(m,br)
        self.names=mult;self.save=shift;self.shift=np.zeros(len(br),int)
    def __getitem__(self,k):
        h,j=k
        if isinstance(h,(int,np.integer)):
            a=self.names[h]
            val=self.val[h,j] if self.br[h] else .055
            return .8*val if j==a[0] or j==a[1] else val
        return np.where(self.br[h],self.val[h,j],.055)*np.where((self.names[h]==j[:,None]).any(-1),.8,1.)
exec(inspect.getsource(ca.account))
def recipes(z,market,base,m,end):
    r,l,o,tv=market
    dates=pd.DatetimeIndex(z['dates']);mo=z['mo'];init=mo[27];n=len(dates)
    D=np.arange(init,end);cash=len(z['keep'])
    ids=base[0][:,:2];wt=base[1][:,:2]
    week=np.r_[True,np.diff(dates.isocalendar().week.to_numpy(int))!=0]
    change=np.r_[True,diffs(ids)]
    def marks(mask):
        ix=D[mask[D]|(D==init)]
        return ix,np.searchsorted(ix,D,side='right')-1
    ix,idx=marks(week|change)
    h=ix[:,None]+o;s=np.minimum(ids[ix],cash-1)
    ret=l[h-1,s]-l[h-22,s]
    hist=r[h[:,None,:]-np.arange(21,0,-1)[None,:,None],s[:,None,:]]
    alert=(ret>np.log(1.20))|((np.nanstd(hist,axis=1,ddof=1)*np.sqrt(252)>.5)&(np.isfinite(hist).sum(1)>=14))
    flag=np.zeros_like(ids,bool);flag[D]=alert[idx]&(ids[D]<cash)
    codes=np.where(flag,ids,-1)
    ix,idx=marks(np.isin(np.arange(n),mo)|change|np.r_[True,diffs(wt)])
    dist=conto.carica(m)['dist'][ix[:,None],ids[ix]]
    risk=wt.copy();risk[D]=np.minimum(wt[D],.04/np.where(base[3][ix,None],dist,.055)[idx])
    hold=wt.copy()
    for i in D[1:]:
        a=wt[i]>0;b=hold[i-1]>0
        if abs(wt[i].sum()-hold[i-1].sum())>1e-10:continue
        if sorted(ids[i,a])==sorted(ids[i-1,b]):
            hold[i]=((ids[i,:,None]==ids[i-1,None,:])*hold[i-1,None,:]).sum(1)
    def variant(weights=wt,brake=False,save=False):
        x=base[1].copy();x[:,:2]=weights
        return (base[0],x,*base[2:6],codes if brake else np.full_like(ids,-1),np.full(n,save,bool))
    red=wt*(1-.25*flag)
    return dict(BP=variant(),RISCHIO=variant(risk),ECCESSO=variant(red),FRENO=variant(brake=True),
        SCUDO=variant(red,True),FERMO=variant(hold),SPESE=variant(save=True),NETTO=variant(brake=True,save=True))
def lavoro(g):
    tab=[]
    for m in M:
        with np.load(q23/f'distanze/{g}_I.npz') as dist:conto.carica(m)['dist']=dist[m]
        with np.load(p29/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        mo=z['mo'];init,st,last,end=mo[[27,48,80,82]]
        dates=pd.DatetimeIndex(z['dates']);base=plan(z,'BP')
        book=recipes(z,bank[m],base,m,end)
        cut=mo[60 if g.endswith('A') else 72]
        rr,ll,o,tv=bank[m]
        short=tuple(a.copy() for a in base)
        for x in short:x[cut:]=0
        pr=recipes(z,(rr[:o+cut-1],ll[:o+cut-1],o,tv[:cut-1]),short,m,cut)
        for k,b in pr.items():
            for a,x in zip(b,book[k]):same(a[init:cut],x[init:cut])
        data={};err=0.;nins=0;norders=0
        iv=np.empty((len(fixed),2,last-init+1))
        for j,k in enumerate(fixed):
            for si,sc in enumerate(scenes[:2]):
                v,f,e=account(m,book[k],init,last,sc,True)
                iv[j,si]=v;err=max(err,e);nins+=len(f)
                assert z['keep'][f['id']].all()
        choices=[];scores=[];ix=np.zeros(len(dates),int);rng=np.random.default_rng(1284)
        for i in range(48,82):
            a,b=mo[i-19],mo[i-1];assert mo[i]-b>=18
            args=(mo[i-19:i]-a,(dates[b]-dates[a]).days/365.2425)
            choice,score=choose(iv[:,:,a-init:b-init+1],*args)
            test=iv.copy();test[:,:,b-init+1:]=rng.uniform(1,1e6,test[:,:,b-init+1:].shape)
            ch,sc=choose(test[:,:,a-init:b-init+1],*args)
            same(choice,ch);same(score,sc)
            choices.append(choice[0]);scores.append(score)
            ix[mo[i]:mo[i+1]]=choice[0]
        data.update(iv=iv,scores=np.array(scores),choices=np.array(choices))
        book['NB']=tuple(np.array([book[name][j] for name in fixed])[ix,np.arange(len(dates))] for j in range(8))
        paths=np.empty((len(labels),len(scenes),end-st+1))
        for j,k in enumerate(labels):
            for si,sc in enumerate(scenes):
                v,f,e=account(m,book[k],st,end,sc)
                assert z['keep'][f['id']].all()
                if si==0 and (g=='FULL' or k=='NB'):
                    short=tuple(a.copy() for a in book[k])
                    for x in short:x[cut:]=0
                    v0,f0,_=account(m,short,st,cut,'base')
                    same(v0,v[:cut-st+1]);same(f0,f[f['day']<cut])
                norders+=len(f);err=max(err,e)
                paths[j,si]=v;data[k+'_'+sc]=f
        with np.load(p29/f'run_{g}_{m}.npz') as a:
            same(paths[0],a['v'][0]);same(iv[0],a['iv'][0])
            for sc in scenes:same(data['BP_'+sc],a['BP_'+sc])
        data['v']=paths
        data['changes']=np.array([np.logical_or.reduce([np.any((a[st:end]!=b[st:end]).reshape(end-st,-1),1) for a,b in zip(book[k],book['BP'])]).sum() for k in labels])
        np.savez_compressed(p29/f'b_{g}_{m}.npz',**data)
        tab.append([g,m,err,nins,norders])
    print(g,flush=True)
    return tab
if __name__=='__main__':
    setup_market()
    bank={m:prices(m) for m in M}
    items=pool(lavoro)
    a=pd.DataFrame(sum(items,[]),columns='gruppo area errore ord_int ord_est'.split())
    a.to_csv(p29/'contiB.csv',index=False)
    print(a.errore.max(),a.ord_int.sum(),a.ord_est.sum())
