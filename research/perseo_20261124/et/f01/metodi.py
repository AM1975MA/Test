"""F01. Diagnostica della selezione fra serie già emesse. Non fornisce istruzioni al conto."""
from archivi_f01 import *
import itertools
from scipy.special import ndtr,ndtri
from scipy.stats import rankdata
grid=pd.read_csv(P/'griglia.csv').to_numpy()
def ix(**kw):
    take=np.ones(len(grid),bool)
    for k,j in kw.items():take&=np.isin(grid[:,'bsraqhk'.index(k)],j)
    return np.flatnonzero(take)
def panels(V,H,A,S,names):
    base=['BP','RELATIVA','W39 SOLO_E','W40 QUALITA','W40B ZERO','W40C GIORNO']
    idx=[names.index('W40/BP'),names.index('W40/RELATIVA'),names.index('W40/SOLO_E'),names.index('W40/QUALITA'),names.index('W40B/ZERO'),names.index('W40C/GIORNO')]
    np.testing.assert_equal(V[0],H[idx[0]]);np.testing.assert_equal(V[4],H[idx[1]])
    np.testing.assert_equal(S[:8],V[:8])
    fixed=['G'+str(i) for i in range(len(V))]
    pf=['SLOT_'+str(i) for i in range(len(S))]
    for i,name in zip(idx,base):names[i]=name
    fn=['F01_'+k+'_'+t for k in ['COPPIA','SOLO1','SOLO2','TUTTO1','TUTTO2','PARI'] for t in 'FTR']
    for i,name in zip(idx,base):
        for j in np.flatnonzero((V==H[i]).all(1))[:1]:fixed[j]=name
    # Tutte le matrici dei layer stretti differiscono per un solo parametro.
    panel={'storico':(H,names),'griglia':(V,fixed),'portafogli':(S,pf),
        'conto':(np.vstack([H,V,S,A]),names+fixed+pf+fn)}
    labels={'primo':[0,16,32],'secondo':[0,8,24],'pesi':[0,24,32,40]}
    for k,b in labels.items():panel[k]=S[b],[pf[i] for i in b]
    for name,key in [('esposizione','b'),('stop','s'),('rientro','r'),('rango','a'),('calibra','q'),('soglia','h'),('liquidita','k'),('alternativa','k')]:
        conditions=dict(b=2,s=0,r=0,a=0,q=1,h=0,k=1);del conditions[key]
        if key=='k':conditions['k']=[0,1,2] if name=='liquidita' else [1,3]
        b=ix(**conditions)
        panel[name]=V[b],[fixed[i] for i in b]
    for i in range(31,41):
        # I nomi brevi assegnati ai controlli appartengono all'archivio W40.
        jj=[j for j,n in enumerate(names) if n.startswith('W'+str(i)) or (i==40 and j in idx)]
        panel['W'+str(i)]=H[jj],[names[i] for i in jj]
    return panel
def load(pair):
    g,m=pair;file=f'{g}_{m}.npz'
    with np.load(Q/('conti_'+file)) as a,np.load(Q/('storia_'+file)) as b:
        dates=pd.DatetimeIndex(a['days']);mo=a['mo']
        np.testing.assert_equal(dates.values,b['dates']);np.testing.assert_equal(mo,b['mo'])
        panel=panels(a['v'],b['v'],a['adapt'],a['slots'],b['nomi'].tolist())
    return dates,mo,panel
def distinct(v,names):
    d={}
    for i,x in enumerate(v):d.setdefault(hashlib.sha256(x.tobytes()).digest(),i)
    ind=list(d.values())
    return v[ind],[names[i] for i in ind],ind
def sharpe(x):
    return x.mean(-1)/np.maximum(x.std(-1,ddof=1),1.e-13)
def neff(x):
    z=x-x.mean(1,keepdims=True)
    z/=np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1.e-12)
    G=z.T@z
    return max(1.,np.trace(G)**2/(G**2).sum())
def cutoff(n):
    if n<=1.+1.e-9:return 0.
    if n<2:return (n-1)*cutoff(2)
    return (1-np.euler_gamma)*ndtri(1-1/n)+np.euler_gamma*ndtri(1-1/(n*np.e))
def psr(x,orig,names,nraw):
    T=x.shape[1];r=sharpe(x)
    z=(x-x.mean(1,keepdims=True))/np.maximum(x.std(1,keepdims=True),1.e-12)
    v=1-(z**3).mean(1)*r+((z**4).mean(1)-1)*r*r/4
    se=np.sqrt(np.maximum(1.e-15,v)/(T-1))
    u=z-(z*z-1)*r[:,None]/2
    lrv=(u*u).mean(1)+sum(2*(1-k/7)*(u[:,k:]*u[:,:-k]).sum(1)/T for k in range(1,7))
    hac=np.sqrt(np.maximum(lrv,1.e-15)/(T-1))
    n=neff(x);n2=neff(x-orig);disp=r.std(ddof=1) if len(r)>1 else np.nan
    ns=[n,n2,len(x),nraw]
    h=np.array([cutoff(i) for i in ns])*disp
    chosen=sorted(set([r.argmax()]+[j for j,name in enumerate(names) if name in ['BP','RELATIVA','W39 SOLO_E','W40 QUALITA','W40B ZERO','W40C GIORNO','F01_PARI_F']]))
    return [[T,names[i],bool(i==r.argmax()),nraw,len(r),n,n2,disp*np.sqrt(12),r[i]*np.sqrt(12),ndtr(r[i]/se[i]),ndtr(r[i]/hac[i]),*ndtr((r[i]-h)/se[i]),*ndtr((r[i]-h)/hac[i]),*list(h*np.sqrt(12))] for i in chosen]
def stats(y):
    log=np.log(y/y[:,:1]);ret=y[:,1:]/y[:,:-1]-1
    return np.stack((log[:,-1],log.min(1),log.max(1),(log-np.maximum.accumulate(log,1)).min(1),ret.sum(1),(np.minimum(ret,0)**2).sum(1),np.full(len(y),ret.shape[1])),0)
def combine(x,y):
    a,b,c,d,e,f,g=x;h,i,j,k,l,m,n=y
    return np.array([a+h,np.minimum(b,a+i),np.maximum(c,a+j),np.minimum(np.minimum(d,k),a+i-c),e+l,f+m,g+n])
def score(x,yrs):
    a,b,c,d,e,f,g=x
    ca=np.expm1(a/yrs)/np.maximum(-np.expm1(d),1.e-12)
    so=e*np.sqrt(252)/np.maximum(np.sqrt(f*g),1.e-12)
    return np.clip(ca,-5,5)+np.clip(so,-5,5)/2
def fold_metrics(r,mo,days,blocks,remove,segments):
    def one(mask):
        sub=np.flatnonzero(mask);assert len(sub)>0
        parts=np.split(sub,np.flatnonzero(np.diff(sub)>1)+1)
        total=0;z=None
        for part in parts:
            a,b=mo[part[0]],mo[part[-1]+1]
            assert (a,b) in segments
            z=segments[a,b] if z is None else combine(z,segments[a,b])
            total+=(days[b]-days[a]).days
        return np.stack([sharpe(r[:,sub]),score(z,total/365.2425)])
    split=np.array_split(np.arange(82),blocks);arr=[];gap=1000;short=82;future=0
    for fold in itertools.combinations(range(blocks),remove):
        test=np.zeros(82,bool);test[np.concatenate([split[i] for i in fold])]=1
        train=~test
        if remove==2:
            train=np.convolve(test.astype(int),np.ones(5,dtype=int),mode='same')==0
            x,y=np.where(train[:,None]&test[None,:])
            dist=mo[np.maximum(x,y)]-mo[np.minimum(x,y)+1]
            gap=min(gap,dist.min());assert gap>=26
            future+=int((x>y).any())
        short=min(short,int(train.sum()))
        arr.append([one(train),one(test)])
    return np.asarray(arr),short,gap if remove==2 else None,future
def pbo(d):
    train=d[:,0];test=d[:,1];n=test.shape[1]
    sel=train.max(1,keepdims=True)-train<=1.e-10
    freq=sel/sel.sum(1,keepdims=True)
    ranks=rankdata(np.round(test,10),axis=1,method='average')
    q=ranks/(n+1)
    if n<2:return [np.nan]*6
    return [np.sum(freq*(q<.5))/len(q),np.sum(freq*(q==.5))/len(q),np.sum(freq*q)/len(q),np.mean(sel.sum(1)>1),np.mean((freq*train).sum(1)),np.mean((freq*test).sum(1))]
def archive(pair):
    g,m=pair
    with np.load(Q/f'dati_{g}_{m}.npz') as ar:
        dates,mo=pd.DatetimeIndex(ar['days']),ar['mo']
        y=ar['ret']
        maps={k:(ar['ix_'+k].tolist(),ar['label_'+k].tolist()) for k in ar['fam']}
        seg=dict(zip(map(tuple,ar['estremi']),ar['tratti']))
        names=ar['nomi'].tolist()
    assert y.shape==(len(names),82) and np.isfinite(y).all() and (y> -1.).all()
    return dates,mo,y,maps,seg,names
def job(pair):
    g,m=pair;days,mo,v,pan,segments,nm=archive(pair)
    base=v[:1]
    probs=[];ris=[];scores={};alts=[]
    for n,r in [(8,4),(8,2),(10,5)]:
        scores[n,r]=fold_metrics(v,mo,days,n,r,segments)
    for k,(A,names) in pan.items():
        local={}
        for i,col in enumerate(A):local.setdefault(col,names[i])
        for i,tag in enumerate(names):
            if tag in ['BP','RELATIVA','W39 SOLO_E','W40 QUALITA','W40B ZERO','W40C GIORNO']:
                local[A[i]]=tag
        indices=list(local);z=v[indices]
        for start in [0,25]:
            if k in ['storico','conto','portafogli','griglia'] or k.startswith('W'):
                probs.extend([[m,g,k,*row] for row in psr(z[:,start:],base[:,start:],list(local.values()),len(names))])
        for (n,r),(d,short,gap,future) in scores.items():
            if n==10 and k not in ('conto','griglia','storico','portafogli'):continue
            for j,metric in enumerate(['Sharpe','Economico']):
                ris.append([m,g,k,'CSCV' if r!=2 else 'CPCV',n,len(d),short,gap,future,metric,len(names),len(indices),*pbo(d[:,:,j,:][:,:,indices])])
        if k in ('conto','storico','griglia','portafogli'):
            sc=sharpe(z);j=int(sc.argmax());mm=local[indices[j]]
            for i,b in enumerate(indices):alts.append([m,g,k,local[b],sc[i]*np.sqrt(12),int(i==j)])
    print(m,g,len(v),flush=True)
    return probs,ris,alts
def check():
    a=np.array([[[0.,1.],[0.,1.]],[[1.,0.],[1.,0.]]])
    assert pbo(a)[0]==0 and pbo(np.stack([a[:,0],1-a[:,1]],1))[0]==1
    assert pbo(np.ones_like(a))[1]==1 and abs(neff(np.tile(np.arange(10.),(5,1)))-1)<1.e-9
    assert abs(neff(np.eye(7))-6)<1.e-8
if __name__=='__main__':
    check()
    results=parallel(job,U if not sys.argv[1:] else U[:3])
    for key,fields,rows in zip(['probabilita','pbo','sharpe'],[
        'area gruppo famiglia mesi metodo primo nominali distinti N_eff N_eff_attivo sd_Sharpe Sharpe PSR PSR_HAC DSR_eff DSR_attivo DSR_distinti DSR_nom DSR_eff_HAC DSR_attivo_HAC DSR_distinti_HAC DSR_nom_HAC soglia_eff soglia_attiva soglia_distinti soglia_nom',
        'area gruppo famiglia tecnica blocchi tagli minimo_training distanza_minima tagli_futuro criterio nominali distinti sotto pari rango pari_interni interno esterno',
        'area gruppo famiglia metodo Sharpe primo'],zip(*results)):
        df=pd.DataFrame(sum(rows,[]),columns=fields.split());prv(key,df)
        if key!='sharpe':
            save(key,df[df.gruppo=='FULL'])
