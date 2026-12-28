"""Seconda implementazione del controllo esteso. Confronti F01 ripresi alla revisione 61718da740f70a3a344cf241763deb8cb800f03d."""
from riscontro import *
from replica import modes,extra
R=P/'riferimento';matrici=Q/'mensili';matrici.mkdir(exist_ok=True)
def source(k):return pd.read_csv(R/(k+'.csv'))
def rebuild(m,g):
    hist=[];t=[]
    for n in range(40,30,-1):
        vv,l,mo,d=read(n,m,g);hist.extend(vv);t.extend(str(n)+'_'+x for x in l)
    with np.load(pan/f'aggiunte_{g}_{m}.npz') as ar:
        hist.extend(ar['v']);t.extend(ar['nomi'])
    assert len(t)==569
    with np.load(extra/f'{g}_{m}.npz') as ar:
        hist.extend(ar['v']);hist.extend(ar['slots'][:48]);hist.extend(ar['adapt'][:18])
    t+=['G'+str(i) for i in range(393)]+['SLOT_'+str(i) for i in range(48)]+[k+'_'+x for k in modes[:6] for x in 'FTR']
    assert len(t)==len(set(t))==1028
    return np.stack(hist),np.array(t),mo,pd.DatetimeIndex(d)
def rankcheck(v,mo,d,blocks,r):
    chunks=np.array_split(np.arange(82),blocks);allb={};obs=[];dist=1000
    x=v[:,mo[1:]]/v[:,mo[:-1]]-1
    def mask(s):
        ind=np.flatnonzero(s);h=None;years=0
        for seq in np.split(ind,np.flatnonzero(np.diff(ind)>1)+1):
            a=mo[seq[0]];b=mo[seq[-1]+1]
            if (a,b) not in allb:allb[a,b]=pieces(v[:,a:b+1])
            h=allb[a,b] if h is None else combine(h,allb[a,b])
            years+=(d[b]-d[a]).days
        cal,so=ratios(h,years/365.2425).clip(-5,5).T
        return np.stack((sr(x[:,ind]),cal+so/2))
    choices=list(itertools.combinations(range(blocks),r))
    if r!=2:
        test=np.stack([mask(np.isin(np.arange(82),np.concatenate([chunks[j] for j in c]))) for c in choices])
        train=test[::-1]
    else:
        for c in choices:
            sel=np.concatenate([chunks[i] for i in c])
            tr=(abs(np.arange(82)[:,None]-sel)>2).all(1)
            gap=min(mo[max(i,j)]-mo[min(i,j)+1] for i in np.flatnonzero(tr) for j in sel)
            dist=min(dist,gap);obs.append([mask(tr),mask(np.isin(np.arange(82),sel))])
        assert dist>=26
        train,test=np.moveaxis(np.stack(obs),1,0)
    return [pbo(train[:,i],test[:,i])[2] for i in (0,1)]
def rcspa(X,b,L):
    d=X-b
    mu=d.mean(1);y=d-mu[:,None];n=y.shape[1];r=1.-1/L
    # Matrice delle covarianze del bootstrap stazionario circolare.
    h=abs(np.subtract.outer(np.arange(n),np.arange(n)))
    sd=np.sqrt(np.maximum(0,(np.einsum('ij,ij->i',y@((1-h/n)*r**h+(h/n)*r**(n-h)),y))))/n
    ok=sd>1.e-12/n;y=y[ok];mu=mu[ok];sd=sd[ok]
    test=mu/sd
    bias=np.where(test < -np.sqrt(2*np.log(np.log(n))),test,0.)
    rc=np.full(4999,-np.inf);spa=rc.copy()
    for i in range(0,len(y),96):
        s=slice(i,i+96);bn=draws(L)@y[s].T
        rc=np.maximum(rc,bn.max(1));spa=np.maximum(spa,(bn/sd[s]+bias[s]).max(1))
    val=lambda arr,y: (1+(arr>=y-1.e-13).sum())/5000 if y>0 else 1.
    return val(rc,mu.max()),val(spa,test.max())
def f(job):
    m,g=job
    v,t,mo,d=rebuild(m,g)
    h=np.array([sig(a) for a in v]);_,ind,punto=np.unique(h,return_index=True,return_inverse=True)
    tag=t[ind[punto]];idx=np.sort(ind);c=source('censimento').set_index(['area','gruppo']).loc[job]
    assert len(ind)==c.distinti_F01 and len(set(h[:569]))==c.distinti
    assert np.array_equal(v[0],v[569])
    X=v[:,mo[1:]]/v[:,mo[:-1]]-1
    assert np.isfinite(X).all() and (X> -1).all()
    np.savez_compressed(matrici/f'{m}_{g}.npz',nomi=t,primo=tag,sha256_NAV=h,mesi=d[mo].values,r_netto=X)
    x=X[idx];a=v[idx]
    res=[]
    for r,b in [(4,8),(2,8),(5,10)]:res+=rankcheck(a,mo,d,b,r)
    sharp=sharpe_adjust(x,t[idx],1028,{'BP':0})
    for L in (6,3,12):res.extend(rcspa(x,X[0],L))
    print(m,g,len(ind),flush=True)
    return [m,g,len(ind),*res],[[m,g,*s] for s in sharp]
if __name__=='__main__':
    jobs=[j for j in pairs if not sys.argv[1:] or j[0] in sys.argv[1:]]
    with get_context('fork').Pool(int(os.getenv('JOBS',2))) as p:output=p.map(f,jobs,chunksize=1)
    ext='_'+'_'.join(sys.argv[1:]) if sys.argv[1:] else ''
    save([x for x,y in output],'integrale'+ext,'area gruppo distinti CSCV8_SR CSCV8_E CPCV8_SR CPCV8_E CSCV10_SR CSCV10_E RC6 SPA6 RC3 SPA3 RC12 SPA12')
    save([p for x,y in output for p in y],'DSR'+ext,'area gruppo mesi criterio metodo nominali distinti N_eff SR_annuo sd_SR_mese cut_eff cut_dist cut_nom PSR DSR_eff DSR_dist DSR_nom PSR_HAC DSR_eff_HAC DSR_dist_HAC DSR_nom_HAC')
