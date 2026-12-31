"""Diagnosi incrementale G4 sui piani F13 e sulle sostituzioni G3L già congelate."""
import sys,inspect
sys.path.insert(0,'g3')
from liquidita import *
from bilancio import times,monthly,perf,bands
U=Path('g4priv')
def masks():
    with np.load('sim3/TR_nav.npz') as z, np.load('sim8/TR_mercato.npz') as tr:
        h=z['lungo_FULL_c1_H'][tr['mo']]
    strong=h[1:]/h[:-1]>=1.1-1.e-12
    i=np.arange(82);ord22=(i>=24)&(i<47)&~strong
    assert ord22.sum()==22 and strong.sum()==13
    return dict(intero=i>=0,prima24=i<48,triennio=(i>=24)&(i<60),ord22=ord22,forti=strong,altri69=~strong,dal24=i>=48,fino25=i<72,
        **{'a'+str(2020+j):(i//12==j) for j in range(7)})
MASK=masks()
def save(a,fn):
    pd.DataFrame(a).to_csv('g4/'+fn+'.csv',index=False,float_format='%.11g')
def path(m,g):return U/(m+'_'+g+'_prove.npz')
def mask_events(ids,new,events):
    # Ricostruzione dell'intero intervallo, incluso un eventuale cambio di colonna.
    label=np.full(ids.shape,-1,int)
    for i,rec in enumerate(events):
        t,j,d=map(int,rec[[0,1,6]])
        while t<len(ids):
            si=np.where((ids[t]==j)&(new[t]==d))[0]
            if not len(si) or label[t,si[0]]!=-1:break
            label[t,si[0]]=i;t+=1
    assert np.array_equal(label>=0,ids!=new)
    return label
def validator(y,o,e,sc,cap,free):
    n=len(y);k=o['day'].astype(int);j=o['id'].astype(int);qty=o['qty']
    assert np.all(qty==np.floor(qty)) and (e['ok'][k,j]).all()
    assert k.min()>=S[sc][0] and k.max()<n-1
    np.testing.assert_allclose(o['fee'],1+abs(o['price']*qty)*S[sc][2]/10000,rtol=0,atol=1.e-8)
    cash=cap-np.r_[0,np.cumsum(np.bincount(k,weights=o['price']*qty+o['fee'],minlength=n))[:-1]]
    assert min(cash)>=-1.e-6
    _,t,i,l=verifica.intervalli(k,j,qty,n)
    mv=np.bincount(t,weights=l*e['op'][t,i],minlength=n)
    div=np.bincount(t,weights=l*e['div'][t,i],minlength=n).cumsum()
    diff=abs(cash+mv+div-y).max()
    assert diff<1.e-6 and min(y)>0
    lim=np.minimum(e['med'][k,j],e['vol'][k,j])
    assert (lim>0).all()
    if not free:
        _,idx=np.unique(k*e['op'].shape[1]+j,return_inverse=True)
        assert np.all(np.bincount(idx,weights=abs(qty))[idx]<=np.floor(S[sc][1]*lim))
    return [len(y),len(o),diff,cash.min()]
def build():
    s=inspect.getsource(compiled).replace("P/'rapido.so'","U/'taglia.so'").replace('band=.01):','band=.01,capital=10000.):').replace('cnt=np.zeros(n)','cnt=np.zeros(n);cnt[0]=capital')
    d=globals().copy();exec(s,d);return d['compiled']
def run(e,g,f):
    now=time.time();m=e['m'];full=g=='FULL';mo=e['mo']
    fast,audit,ids,w,q,h,end=f(e,g);arg=getclosurevars(fast).nonlocals['inp']
    base=load(file(e,g));origin=load(file(e,g,'liq'))
    new,ev=assign(e,g,ids,w,q,base)
    np.testing.assert_array_equal(new,origin['alternative'])
    np.testing.assert_allclose(ev,origin['eventi'],atol=1e-10,rtol=1.e-10, equal_nan=True)
    events=ev[ev[:,6]>=0];label=mask_events(ids,new,events)
    stats=[];data=dict(ev=events,label=label)
    med,vol=arg[5],arg[7];b=getclosurevars(audit).nonlocals
    def sim(sc,ii,capital=10000.,free=False,strict=False):
        arg[13]=np.ascontiguousarray(ii,'i')
        if free:arg[5],arg[7]=e['wide']
        else:arg[5],arg[7]=med,vol
        y,o,_=fast(sc,capital=capital)
        stats.append(validator(y,o,e,sc,capital,free))
        if strict:verifica.conto(e,sc,0,ii,w,q,b['br'],b['cp'],b['dist'],y,o)
        return y,o
    for sc in S:
        for tag,ii in [('Z',ids),('W',new)]:
            tok=sc+tag
            for suffix,V,free in ([('',10000,False),('n',10000,True)]+([('p',5000,False),('g',20000,False)] if full else [])):
                y,o=sim(sc,ii,V,free,strict=not suffix)
                if suffix=='':
                    if tag=='Z':
                        verify(y,o,base[sc],base[sc+'o'])
                        verify(y,o,e['ref'][key(g,sc,'Z')],e['orders'][key(g,sc,'Z')])
                    else:verify(y,o,origin[tok],origin[tok+'o'])
                data[tok+suffix]=y;data[tok+suffix+'o']=o
    if full:
        # Modificare solo gli eventi soppressi, lasciando tutte le altre proposte immutate.
        items=[];by={}
        def drop(cause,idx,removed):
            removed=tuple(sorted(set(map(int,removed))))
            if removed not in by:
                alt=new.copy();sel=np.isin(label,removed);alt[sel]=ids[sel]
                vv=np.array([sim(sc,alt,strict=True)[0] for sc in S])
                by[removed]=len(by);data['d'+str(by[removed])]=vv
            items.append([cause,idx,by[removed],len(removed)])
            return data['d'+str(by[removed])]
        loo=np.array([drop(0,j,[j]) for j in range(len(events))])
        z=np.array([data[sc+'Z'] for sc in S]);vw=np.array([data[sc+'W'] for sc in S])
        for cause,col in [(1,1),(2,6)]:
            for j in np.unique(events[:,col]):drop(cause,int(j),np.flatnonzero(events[:,col]==j))
        groups=[]
        for i,sc in enumerate(S):
            delta=vw[i,-1]-loo[:,i,-1]
            pick=[int(k) for k in np.argsort(-delta) if delta[k]>1.e-6][:3]
            groups.append(pick+[-1]*(3-len(pick)));drop(3,i,pick)
        data['remove']=np.array(items);data['top']=np.array(groups)
    data['stats']=np.array(stats)
    np.savez(path(m,g),**data)
    print(m,g,len(events),len(stats),round(time.time()-now,2),flush=True)
if __name__=='__main__':
    f=build()
    for m in ['TR','USA','EU']:
        e=area(m);market(e)
        e['wide']=[np.ascontiguousarray(np.where(e[k]>0,1.e14,0.),float) for k in ['med','vol']]
        for g in sys.argv[1:] or G:
            if not path(m,g).exists():run(e,g,f)
