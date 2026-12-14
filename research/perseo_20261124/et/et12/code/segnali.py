"""Signal reconstruction from frozen plans and lagged market information."""
from previsione import *
from itertools import product
from types import SimpleNamespace
def npz(f):
    with np.load(f) as a:return {k:a[k] for k in a}
def target(u,mask,weights=None,residual='normale'):
    i=np.arange(u.n)
    ok=~mask[i[:,None],u.ids] & (u.ids<u.cash)
    wa=u.wa if weights is None else weights
    p=np.column_stack([wa,1.-wa])
    if residual=='normale':
        p=np.where(ok.all(1)[:,None],p,.5)
    elif residual=='Limitata':p=np.where(ok.all(1)[:,None],p,np.minimum(p,.5))
    elif residual!='Residuo':raise KeyError(residual)
    p=p*ok*u.factor[:,None]
    t=np.zeros_like(u.c.tape)
    t[i[:,None],u.ids]=p;t[:,u.cash]=1.-t.sum(1)
    assert np.min(t)>-1.e-10 and np.max(t[:,:-2])<=.75+1.e-10
    return t
def trail(u,confirm=False):
    """Today means the open, with the most recent close at t-1."""
    n=u.n;entry=np.zeros(u.cash);peak=entry.copy();internal=entry.astype(bool);visible=internal.copy()
    shape=u.c.tape.shape
    values={s:np.zeros(shape,bool) for s in ['hit','rebound','cancel','state','visible','broken']}
    highs=np.full(shape,np.nan);basis=highs.copy()
    last=set()
    for k in range(n):
        names=set(u.ids[k])-{u.cash}
        for j in last-names:
            internal[j]=visible[j]=False;entry[j]=peak[j]=0.
        for j in names:
            p=u.prev[k,j];w=u.width[k,j]
            if j not in last:entry[j]=peak[j]=p if np.isfinite(p) else 0.
            if np.isfinite(p):
                peak[j]=max(peak[j],p)
                broken=(entry[j]>0 and peak[j]>=entry[j]*(1.+w) and p<peak[j]*(1.-w))
                values['broken'][k,j]=broken
                if internal[j]:
                    if u.recover[k,j]:
                        internal[j]=False;entry[j]=peak[j]=p
                        values['rebound'][k,j]=True
                elif broken:
                    internal[j]=True;values['hit'][k,j]=True
                if (confirm and k>=u.c.start and u.review[k] and internal[j] and not visible[j]
                    and np.isfinite(w) and not broken):
                    internal[j]=False;values['cancel'][k,j]=True
            highs[k,j]=peak[j];basis[k,j]=entry[j]
        if u.review[k]:visible=internal.copy()
        values['visible'][k,:u.cash]=visible;values['state'][k,:u.cash]=internal
        last=names
    return SimpleNamespace(**values,peak=highs,basis=basis)
def spans(a):
    rows,cols=np.where(a&~np.vstack((np.zeros((1,a.shape[1]),bool),a[:-1])))
    for k,j in zip(rows,cols):
        e=k+1
        while e<len(a) and a[e,j]:e+=1
        yield int(k),int(e),int(j)
def stability(u):
    """Relative winning blocks through prior close. No future inputs."""
    ns=u.wa.copy();one=ns.copy()
    dataout=[]
    for k in range(u.n):
        if k<u.c.start or not (u.review[k] or u.c.q['events'][k]):continue
        w=u.wa[k]
        if min(w,1.-w)>.2500001:
            val=w;cnt=np.nan;valid=False
        else:
            fav,other=u.ids[k] if w>.5 else u.ids[k,::-1]
            knots=k-1-np.arange(12,-1,-1)*5
            px=u.close[knots][:,[fav,other]]
            valid=bool(knots[0]>=0 and np.isfinite(px).all() and (px>0).all())
            cnt=int((np.diff(np.log(px),axis=0)[:,0]>np.diff(np.log(px),axis=0)[:,1]).sum()) if valid else np.nan
            val=(2/3 if w>.5 else 1/3) if valid and cnt<8 else w
            dataout.append(dict(market=u.c.m,k=k,date=u.c.days[k],plan=bool(u.c.q['events'][k]),first_in_month=u.first[k],
                favorite=u.c.q['tickers'][fav],second=u.c.q['tickers'][other],fav=fav,other=other,
                both=bool(not u.std.visible[k,[fav,other]].any()),valid=valid,wins=cnt,cut=valid and cnt<8,
                last_input=u.c.days[k-1],weight=val if w>.5 else 1.-val))
        ns[k]=val
        if u.c.q['events'][k]:one[k]=val
    for k in range(u.c.start,u.n):
        if not u.c.q['events'][k]:
            if not u.review[k]:ns[k]=ns[k-1]
            one[k]=one[k-1]
    return ns,one,pd.DataFrame(dataout)
@lru_cache(maxsize=4)
def prepare(version,m,cut=None):
    imposta(version,cut or '2024-06-14')
    c=data(m,'cut' if cut else 'main');n=len(c.days);q=c.q;cash=len(q['tickers'])-2
    b=npz(D/version/(m+'_aux.npz'));ids=np.stack([q['d1'][0],q['d2'][0]],axis=1)
    plans=read(D/'piani.csv').query('market==@m').set_index('date').loc[:c.days[-1]]
    assert (pd.to_datetime(plans.known)<plans.index).all()
    assert plans.index.equals(c.days[q['events']])
    wa=plans.weight_a.reindex(c.days,method='ffill').fillna(.5).to_numpy()
    factor=np.where(b['risk'][:n],.5,1.)
    close=pd.DataFrame(q['C']).where(q['low_observed'])
    prev=close.shift().to_numpy();up=(close>close.shift(5)).shift(1,fill_value=False).to_numpy()
    width=np.clip(2*np.sqrt(5)*np.log(close).diff().rolling(21,min_periods=18).std().shift(1).to_numpy(),.08,.18)
    reviews=(np.arange(n)%5==0)|np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]
    first=c.days.isin(plans.index[~plans.index.to_period('M').duplicated()])
    u=SimpleNamespace(n=n,ids=ids,cash=cash,c=c,b=b,prev=prev,close=close.to_numpy(),width=width,wa=wa,
                      factor=factor,review=reviews,first=first,recover=up&(prev>close.shift(2).rolling(10).max().to_numpy()))
    u.std=trail(u);u.con=trail(u,True)
    base=target(u,u.std.visible)
    u.err=np.max(abs(base-c.tape));assert u.err<1.e-10,(m,u.err,c.days[np.argmax(abs(base-c.tape).max(1))])
    u.stable,u.static,u.dec=stability(u)
    u.score=npz(R/f'{version}_{m}_freno.npz')['score'][:n]
    return u
@lru_cache(maxsize=24)
def proposal(version,m,policy,cut=None):
    u=prepare(version,m,cut);x=u.std;vis=x.visible.copy()
    if policy=='F7':return u.b['f7'][:u.n].copy()
    if policy=='UNICA':return u.c.tape.copy()
    if policy in ('Conferma','Misto'):vis=u.con.visible.copy()
    if policy=='Subito':vis &= x.state
    if policy=='Immediata':vis |= x.state
    if policy in ['Cinque','Subito']:
        for k,e,j in spans(x.visible):
            if policy=='Cinque':vis[k+5:e,j]=False
            else:
                r=np.flatnonzero(x.rebound[k:e,j])
                if len(r):vis[k+r[0]:e,j]=False
    if policy in ['Senza','NoTrail']:vis[:]=False
    w=u.stable if policy in ['Stabile','Misto'] else u.static if policy=='SoloPiano' else u.wa
    t=target(u,vis,w,policy if policy in ['Residuo','Limitata'] else 'normale')
    if policy!='NoTrail':t[:u.c.start]=u.c.tape[:u.c.start]
    return t
if __name__=='__main__':
    for m in MARKETS:
        u=prepare('D2',m)
        print(m,u.err,[(u.c.days[k].date().isoformat(),u.c.q['tickers'][j],e-k) for k,e,j in spans(u.std.visible) if e>u.c.start])
        print('conferma',np.sum(u.con.cancel),'recuperi',np.sum(u.std.rebound[u.c.start:]),'decisioni',len(u.dec))
