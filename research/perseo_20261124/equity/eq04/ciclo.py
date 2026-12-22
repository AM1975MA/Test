"""EQ04 · input troncati alla seduta disponibile. Eseguire dalla radice di EQ02."""
import sys
sys.path.insert(0,'eq03')
from modello import np,pd,Path,dates,names,c,o,spy,n,info,design,bins,model,softmax
out=Path('eq04')
tmp=Path('tmp04')
tmp.mkdir(exist_ok=True)
modes=['L','W','WT','WC','WM']
phases=['accumulazione','inizio_rialzo','accelerazione_rialzista','rialzo_maturo',
        'distribuzione','inizio_ribasso','accelerazione_ribassista','esaurimento_ribasso']
strength=np.array([.25,.75,1,.5,-.25,-.75,-1,-.5])
def save(x,name):
    pd.DataFrame(x).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def calendar(dd):
    # Piano alla seconda seduta del mese. Nessuna condizione di disponibilità futura.
    k=1+np.flatnonzero(~dd.to_period('M').duplicated())
    return k[(k>=127)&(k<len(dd))]
ix=calendar(dates)
test=np.flatnonzero(dates[ix].year>=2024)
def weeks(dd,a,b):
    # Deadline di venerdì strettamente precedente al segnale inclusivo b.
    # In caso di festa usa l'ultima chiusura disponibile.
    friday=pd.date_range(dd[a]+pd.Timedelta(days=1),dd[b]-pd.Timedelta(days=1),freq='W-FRI')
    end=dd[:b+1].searchsorted(friday,side='right')-1
    return np.unique(end[(end>a)&(end<b)])
def snapshot(cl,sp):
    # Input già tagliati. k è il numero di chiusure note.
    k=len(cl)
    base,reg,grp,cnt=info(cl,sp,k)
    def peer(x):
        return np.divide(np.bincount(grp,weights=x)[grp]-x,cnt,out=np.zeros(n),where=cnt>0)
    def ret(h,lag=0):
        v=cl[-1-lag]/cl[-1-lag-h]-1
        return np.column_stack((v,peer(v),np.full(n,sp[-1-lag]/sp[-1-lag-h]-1)))
    r5,r21,r63,old5,old21=ret(5),ret(21),ret(63),ret(5,5),ret(21,5)
    assert np.array_equal(reg,( (r21>0)&(r63>0) ).astype(int)-( (r21<0)&(r63<0) ).astype(int))
    # Il segno a 21 sedute divide i due rami. Il rimbalzo e la correzione hanno priorità.
    P=np.where(r21>=0,
        np.where(r5<0,4,np.where((old21<=0)|(r63<=0),1,np.where(r5>old5,2,3))),
        np.where(r5>0,0,np.where((old21>=0)|(r63>=0),5,np.where(r5<old5,6,7))))
    # Durata del segno del trend a 21 sedute, campionato ogni cinque sedute.
    age=np.zeros((n,3))
    live=np.ones_like(age,dtype=bool)
    for lag in range(5,41,5):
        live&=((ret(21,lag)>=0)==(r21>=0))
        age+=live/8
    rr=cl[-43:][1:]/cl[-43:][:-1]-1
    market=sp[-42:]/sp[-43:-1]-1
    vratio=lambda x:np.clip(np.log((x[-10:].std(axis=0)+1e-5)/(x.std(axis=0)+1e-5)),-1,1)
    vol=np.column_stack([vratio(rr),vratio(np.array([peer(x) for x in rr])),np.full(n,vratio(market))])
    pos=(r21[:,0]>0).astype(float)
    breadth=np.column_stack([peer(pos),np.full(n,pos.mean())])-.5
    # Intensità e accelerazione normalizzate per il rischio recente.
    scale=np.column_stack([rr.std(axis=0),np.array([peer(x) for x in rr]).std(axis=0),np.full(n,market.std())])*np.sqrt(5)
    scale=np.maximum(.005,scale)
    speed=np.clip(r5/scale,-3,3)/3
    acc=np.clip((r5-old5)/scale,-3,3)/3
    return base,reg,P,age,vol,breadth,speed,acc,grp,cnt
def step(cl,sp,dd,k,prev,last):
    assert len(cl)==len(sp)==len(dd)==k
    now=snapshot(cl,sp)
    B,S,P,age,vol,br,speed,acc,G,N=now
    pq=P if last is None else last
    zz=strength[P]
    prior=strength[pq]
    common=np.concatenate([np.eye(8)[P].reshape(n,24),age,vol,br,speed,acc,prior,
                         np.diff(zz,axis=1)/2],axis=1)
    # Il gruppo viene ricalcolato alla data di ogni lettura.
    win=[] if prev is None else weeks(dd,prev-1,k-1)
    route=[snapshot(cl[:j+1],sp[:j+1]) for j in win]
    if route:
        ph=np.stack([z[2] for z in route])
        middle=strength[ph]
        path=np.concatenate([prior[None],middle,zz[None]],axis=0)
        variation=np.abs(np.diff(path,axis=0)).sum(axis=0)-np.abs(zz-prior)
        # Cinque caratteristiche per livello, più due quote di partecipazione.
        W=np.stack([middle.mean(axis=0),variation/6,(ph==4).mean(axis=0)-(ph==0).mean(axis=0),
                    np.mean([z[4] for z in route],axis=0),np.mean([z[7] for z in route],axis=0)],axis=-1)
        wb=np.mean([z[5] for z in route],axis=0)
    else:
        W=np.zeros((n,3,5))
        wb=np.zeros((n,2))
    return (B,S,common,W,wb,P,G,N),[(j,z[2],z[8]) for j,z in zip(win,route)]
def main():
    data=[];stamps=[];ph=[];groups=[];audit=[]
    last=prev=None
    for u,k in enumerate(ix):
        pack,seq=step(c[:k],spy[:k],dates[:k],k,prev,last)
        data.append(pack)
        last=pack[5]
        for j,p,g in seq:
            stamps.append((u,j));ph.append(p);groups.append(g)
            assert prev-1<j<k-1
        audit.append(dict(plan=dates[k],signal=dates[k-1],previous=dates[prev-1] if prev else None,
             weeks=len(seq),first=dates[seq[0][0]] if seq else None,last=dates[seq[-1][0]] if seq else None,
             min_peers=pack[-1].min(),isolated=(pack[-1]==0).sum()))
        prev=k
        if u%10==0:print('Stati',u,dates[k].date(),flush=True)
    B,S,F,W,A,P,G,N=map(np.stack,zip(*data))
    ref=np.load('tmp03/stime.npz')
    for key,v in [('B',B),('S',S),('G',G),('ix',ix)]:
        np.testing.assert_array_equal(ref[key],v)
    base=design(B,S,None,'TCM')
    L=np.concatenate((base,F),axis=-1)
    assert np.isfinite(L).all() and np.isfinite(W).all()
    np.savez(tmp/'input.npz',L=L,W=W,A=A,P=P.astype('i1'),G=G.astype('i2'),when=stamps,
             phase=np.array(ph,dtype='i1'),groups=np.array(groups,dtype='i2'),ix=ix,names=names)
    save(audit,'calendario')
    print('OK',L.shape,W.shape,len(stamps),flush=True)
if __name__=='__main__':main()
