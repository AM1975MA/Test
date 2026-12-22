"""Esiti per rinnovo, codici consecutivi, bande e confronti appaiati."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess,hashlib
from pathlib import Path
for f in ['input','locked']:subprocess.run(['sha256sum','--quiet','-c','s4/'+f+'.sha256'],check=True)
for line in Path('s3/results.sha256').read_text().splitlines():
    h,f=line.split()
    if f.startswith('priv3/y'):assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
def pct(x,y):return np.divide(100*x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def save(x,path):pd.DataFrame(x).to_csv(path,index=False,float_format='%.10g')
def ba(c):return .5*(pct(c[...,0],c[...,1])+pct(c[...,2],c[...,3]))
def rates(c):
    return np.stack([ba(c),pct(c[...,5],c[...,4]),pct(c[...,7],c[...,6])],axis=-1)
def vectors(v):
    u=rates(v)
    return u[...,4:5,:]-u[...,[0,2],:]
def bootstrap(v):
    rng=np.random.default_rng(17208)
    est=vectors(v.sum(0));drops=[]
    for year in range(3):
        keep=np.arange(34)//12!=year
        c=v.copy()
        c[~keep,:,:4]=0
        c[~(keep&np.r_[False,keep[:-1]]),:,4:]=0
        drops.append(vectors(c.sum(0)))
    for L in (3,6):
        starts=rng.integers(0,34,size=(10000,(34+L-1)//L))
        ix=((starts[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34))
        np.add.at(count,(np.arange(10000)[:,None],ix),1)
        draws=vectors((count@v.reshape(34,-1)).reshape(10000,v.shape[1],8))
        for b,bm in enumerate(['S','B']):
            for k,metric in enumerate(['BA','F','T']):
                a=draws[:,b,k];nan=np.isnan(a).sum()
                lo,hi=np.nanquantile(a,[.025/6,1-.025/6])
                leave=np.array(drops)[:,b,k]
                test=lambda z:z<0 if k==1 else z>(-2 if k==0 else -5)
                good=bool(nan<100 and test(hi if k==1 else lo) and test(leave).all() and test(est[b,k]))
                bands.append(dict(m=m,g=g,base=bm,metric=metric,L=L,estimate=est[b,k],lo=lo,hi=hi,nan=nan,
                 omit24=leave[0],omit25=leave[1],omit26=leave[2],passes=good))
def confusion(z,sel):
    use=np.flatnonzero(sel);t=month[use];p=up[use];call=z[use]>0
    key=t*(1+fam.max())+fam[use];w=1/np.bincount(key)[key]
    w=w/np.bincount(t,w)[t]
    def by(v):return np.bincount(t,v,minlength=34)
    def allcols(h):return np.stack([by(w*h*a) for a in call.T],1)
    a=by(w*p)[:,None];b=by(w*~p)[:,None]
    return np.stack(np.broadcast_arrays(allcols(p),a,b-allcols(~p),b),-1)
def transition(z,take):
    ix=np.flatnonzero(take);before=prev[ix];t=month[ix]
    changed=z[ix]!=z[before];reversed_=up[ix]!=up[before];right=(z[ix]>0)==up[ix,None]
    def by(v):return np.bincount(t,v,minlength=34)
    def count(k):return np.stack([by(x) for x in k.T],1)
    return np.stack(np.broadcast_arrays(by(~reversed_)[:,None],count(changed&~reversed_[:,None]),
        by(reversed_)[:,None],count(changed&reversed_[:,None]),count(changed&reversed_[:,None]&right)),-1)
def evaluate(sel,j,conditional=False):
    keep=sel.copy()
    if conditional:keep&=calls[:,-1]!=0
    paired=keep&(prev>=0)&keep[prev]
    mask=keep&ex;both=paired&ex&ex[prev]
    nz=paired&nonzero&nonzero[prev]
    separate=both&(day-day[prev]>=20)
    z=calls if conditional else calls[:,:-1]
    conf=confusion(z,mask)
    tv=transition(z,both)
    v=np.concatenate([conf,tv[:,:,:4]],axis=2)
    if j==90 and not conditional:
        data[m+'_'+g]=v
        if g=='A2_dec':bootstrap(v)
    def base_stats(c):
        return dict(stable=c[:,0],false=c[:,1],reversed=c[:,2],hit=c[:,3],
        F=pct(c[:,1],c[:,0]),T=pct(c[:,3],c[:,2]),both_right=c[:,4],both_wrong=c[:,3]-c[:,4],
        right_rate=pct(c[:,4],c[:,2]),precision=pct(c[:,3],c[:,3]+c[:,1]),
        balanced_change=(100-pct(c[:,1],c[:,0])+pct(c[:,3],c[:,2]))/2)
    totals=conf.sum(0);tm=tv.sum(0)
    metrics=base_stats(tm)
    correct=z[mask]>0;positive=up[mask,None]
    one=(z[paired]!=z[prev[paired]]).sum(0)
    metrics.update(BA=ba(totals),tpr=pct(totals[:,0],totals[:,1]),tnr=pct(totals[:,2],totals[:,3]),
        changes=one,change_rate=pct(one,paired.sum()),tp=(correct&positive).sum(0),tn=(~correct&~positive).sum(0))
    basic=dict(m=m,g=g,basket=ids[j],n=keep.sum(),valid=(keep&ok).sum(),ext=mask.sum(),rise=up[mask].sum(),
     pairs=paired.sum(),ext_pairs=both.sum(),ext_dates=len(np.unique(month[both])),coverage=pct(keep.sum(),sel.sum()).item(),
     pair_coverage=pct(both.sum(),(sel&(prev>=0)&sel[prev]&ex&ex[prev]).sum()).item())
    for k,method in enumerate(labels[:len(totals)]):
        row=dict(**basic,method=method,**{a:b[k] for a,b in metrics.items()})
        if conditional:
            if method in ['S','R','B','H20','B20']:abst.append(row)
        elif j==90:catalog.append(row)
        else:individual.append(row)
    if j!=90:return
    if conditional:return
    for scope,ind in [('nonoverlap',separate),('all_nonzero',nz)]:
        other=base_stats(transition(z,ind).sum(0))
        for k,method in enumerate(labels[:-1]):
            check.append(dict(m=m,g=g,scope=scope,method=method,pairs=ind.sum(),**{a:b[k] for a,b in other.items()}))
    for year in range(3):
        # Come da piano, il mese di arrivo assegna il cambio all'anno.
        take=np.arange(34)//12==year
        r=base_stats(tv[take].sum(0))
        r['BA']=ba(conf[take].sum(0))
        for k,method in enumerate(labels[:-1]):
            annual.append(dict(m=m,g=g,year=year+2024,method=method,**{a:b[k] for a,b in r.items()}))
    for k,method in enumerate(labels[:-1]):
        dba=ba(conf[:,k])
        for i,dt in enumerate(dates):
            monthly.append(dict(m=m,g=g,method=method,date=dt,BA=dba[i],stable=tv[i,k,0],false=tv[i,k,1],
                reversed=tv[i,k,2],hit=tv[i,k,3],correct_reversal=tv[i,k,4]))
    # Rispetto a B, distinguere eventi di cambio rimossi e nuovi.
    for k in [0,1,2]:
        alt=z[both,4]!=z[prev[both],4];base=z[both,k]!=z[prev[both],k]
        rev=up[both]!=up[prev[both]]
        for tag,w in [('unchanged',~rev),('reversed',rev)]:
            paired_events.append(dict(m=m,g=g,base=labels[k],truth=tag,n=w.sum(),both=(alt&base&w).sum(),
             removed=(~alt&base&w).sum(),added=(alt&~base&w).sum(),neither=(~alt&~base&w).sum()))
catalog=[];individual=[];annual=[];check=[];monthly=[];bands=[];abst=[];paired_events=[];data={}
ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');x=r['X'];bits=r['bits'];groups=list(r['groups']);dates=r['dates']
    p=np.load('priv4/'+m+'.npz');calls=p['calls'];labels=list(p['labels']);day=p['day'];prev=p['prev']
    np.testing.assert_array_equal(p['keys'],x[:,[1,-1]])
    fam=x[:,2].astype(int);month=x[:,-1].astype(int)
    y=np.load('priv3/y'+m+'.npy');ok=np.isfinite(y);ex=ok&(abs(y)>=.03);nonzero=ok&(y!=0);up=y>0
    for g in ['A2_dec','cat','common','O_dec','O_10','F7']:
        flags=(bits&(1<<groups.index(g)))!=0
        for j,sel in enumerate(flags):
            evaluate(sel,j)
            if j==90:evaluate(sel,j,True)
    print(m,'ok',flush=True)
np.savez_compressed('priv4/monthly.npz',**data)
save(individual,'priv4/panieri.csv');save(monthly,'priv4/periodi.csv')
for name,v in [('summary',catalog),('annual',annual),('sensitivity',check),('bands',bands),('abstain',abst),('events',paired_events)]:
    save(v,'s4/'+name+'.csv')
x=pd.DataFrame(individual)
summ=[]
for (m,g),z in x.groupby(['m','g']):
    group=z.set_index(['method','basket'])
    for method in labels[:-1]:
        hh=group.loc[method]
        for base in ['S','R','B']:
            orig=group.loc[base]
            dif=hh[['BA','F','T']]-orig[['BA','F','T']]
            avail=dif.dropna()
            flag=(avail.F<0)&(avail.BA>=-2)&(avail['T']>=-5)
            rec=dict(m=m,g=g,method=method,base=base,n=len(avail),meet=flag.sum())
            for key in ['BA','F','T']:
                v=hh[key].dropna();d=dif[key].dropna()
                rec.update({key:v.median() if len(v) else np.nan,'d'+key:d.median() if len(d) else np.nan,
                  'n'+key:len(d),'better'+key:((d<0) if key=='F' else (d>0)).sum()})
            summ.append(rec)
save(summ,'s4/baskets.csv')
old=pd.read_csv('s3/switch.csv')
for row in catalog:
    if row['method'] not in ['S','R']:continue
    q=old[(old.m==row['m'])&(old.g==row['g'])&(old.model==('S' if row['method']=='S' else 'Rold'))].iloc[0]
    for k,h in [('pairs','pairs'),('changes','changed'),('ext_pairs','both'),('reversed','reversed'),('hit','recognized'),('false','false_reversals')]:
        assert row[k]==q[h],(k,row,q)
print(pd.DataFrame(catalog).query("m=='TR' and g=='A2_dec'")[['method','changes','false','hit','both_right','F','T','BA','tpr','tnr']].round(2))
