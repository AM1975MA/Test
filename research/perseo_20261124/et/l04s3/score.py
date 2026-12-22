"""Esiti solo dopo il blocco di entrambi gli stadi."""
import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import numpy as np,pandas as pd,subprocess
from itertools import permutations
subprocess.run('sha256sum --quiet -c s3/locked.sha256'.split(),check=True)
subprocess.run('sha256sum --quiet -c s2/locked.sha256'.split(),check=True)
def rat(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def ba(c):return 50*(rat(c[...,0],c[...,1])+rat(c[...,2],c[...,3]))
def phi(b):
    ans=np.zeros(b.shape[:-1]+(3,))
    for perm in permutations(range(3)):
        l=0
        for j in perm:
            k=l|(1<<j)
            ans[...,j]+=(b[...,k]-b[...,l])/6
            l=k
    np.testing.assert_allclose(ans.sum(-1),b[...,7]-b[...,0],atol=1e-10,equal_nan=True)
    return ans
def save(d,f):pd.DataFrame(d).to_csv(f,index=False,float_format='%.10g')
def names(f):return [''.join(v for i,v in enumerate(f) if j&(1<<i)) or 'base' for j in range(8)]
def weights(lines):
    t=month[lines];key=t*(1+fam.max())+fam[lines]
    v=1/np.bincount(key)[key]
    return v/np.bincount(t,v)[t]
def aggregate(lines):
    t=month[lines];w=weights(lines);true=pos[lines];call=calls[lines]
    def sums(v):return np.bincount(t,v,minlength=34)
    def conf(g):
        return np.stack([sums(w*g*call[:,i]) for i in range(call.shape[1])],1)
    p=sums(w*true)[:,None];n=sums(w*~true)[:,None]
    return np.stack(np.broadcast_arrays(conf(true),p,n-conf(~true),n),-1)
def model(b):
    return dict(BA=b[7],BA_D=b[8],BA_Rold=b[-1],BA_raw=b[15],BA_Rnew=b[4],BA_MGfull=b[23],BA_MGraw=b[31],**dict(zip(['M','S','R'],phi(b[:8]))))
def contrasts(c,idx):
    b=ba(c[idx].sum(-3))
    return np.concatenate([phi(b[...,:8]),(b[...,7]-b[...,-1])[...,None]],-1)
def test(c):
    rng=np.random.default_rng(17206)
    est=contrasts(c,np.arange(34))
    omit=np.array([contrasts(c,np.flatnonzero(year!=y)) for y in range(2024,2027)])
    for length in [3,6]:
        s=rng.integers(0,34,size=(5000,(34+length-1)//length))
        idx=((s[:,:,None]+np.arange(length))%34).reshape(5000,-1)[:,:34]
        # Riutilizzo i conteggi mensili per ridurre la memoria.
        v=np.vstack([contrasts(c,t) for t in np.array_split(idx,50)])
        for k,what in enumerate(['M','S','R','MSR-Rold']):
            lo,hi=np.nanquantile(v[:,k],[.025/4,1-.025/4])
            miss=(~np.isfinite(v[:,k])).sum()
            good=bool(miss<50 and lo*hi>0 and lo*est[k]>0 and (omit[:,k]*est[k]>0).all())
            bands.append(dict(m=m,effect=what,block=length,estimate=est[k],low=lo,high=hi,missing=miss,
               omit24=omit[0,k],omit25=omit[1,k],omit26=omit[2,k],passes=good))
def detail(g,ix,c):
    total=c.sum(0);b=ba(total);daily=ba(c)
    w=weights(ix);w/=w.sum()
    for j,key in enumerate(labels):
        tp,p,tn,n=total[j]
        models.append(dict(m=m,g=g,system='MSR' if j<16 else ('MGR' if j<32 else 'ET172'),model=key,
         BA=b[j],sensitivity=100*rat(tp,p),specificity=100*rat(tn,n),up_calls=calls[ix,j].sum(),
         tp=(calls[ix,j]&pos[ix]).sum(),tn=(~calls[ix,j]&~pos[ix]).sum(),n=len(ix),rise=pos[ix].sum(),
         dates=np.isfinite(daily[:,j]).sum(),above=(daily[:,j]>50+1e-10).sum(),
         accuracy=100*w@(calls[ix,j]==pos[ix])))
    for offset,sysname in [(0,'MSR'),(16,'MGR')]:
        full=calls[ix,offset+7]
        for j,factor in enumerate(sysname):
            k=offset+7-(1<<j)
            other=calls[ix,k]
            flips.append(dict(m=m,g=g,system=sysname,factor=factor,delta=b[offset+7]-b[k],n=len(ix),
                changed=(other!=full).sum(),fix=((full!=other)&(full==pos[ix])).sum(),harm=((full!=other)&(full!=pos[ix])).sum(),
                weighted_change=100*w@(full!=other),phi=phi(b[offset:offset+8])[j]))
    for yr in [2024,2025,2026]:
        by=ba(c[year==yr].sum(0))
        years.append(dict(m=m,g=g,year=yr,**model(by)))
    for i,dt in enumerate(ref['dates']):
        monthly.append(dict(m=m,g=g,date=dt,n=(month[ix]==i).sum(),**model(daily[i])))
    if g=='cat':test(c)
def briers(g,lines,ix):
    w=weights(lines);w/=w.sum()
    wt=weights(ix);wt/=wt.sum()
    Y=np.c_[ex[lines]&pos[lines],ex[lines]&~pos[lines],~ex[lines]].astype(float)
    for k,f in enumerate(['MSR','MGR']):
        for j,nm in enumerate(names(f)):
            p,q=z[lines,k,j,:].T
            probs=np.c_[p*q,p*(1-q),1-p]
            np.testing.assert_allclose(probs.sum(1),1)
            u=z[ix,k,j,1]
            scores.append(dict(m=m,g=g,system=f,model=nm,Brier3=w@((probs-Y)**2).sum(1),
               BrierQ=wt@((u-pos[ix])**2),avgQ=wt@u,realQ=wt@pos[ix],
               positive=w@probs[:,0],negative=w@probs[:,1],realP=w@Y[:,0],realN=w@Y[:,1]))
        probs=np.c_[p*q,p*(1-q),1-p]
        for t in range(3):
            for l in range(5):
                take=np.minimum((probs[:,t]*5).astype(int),4)==l
                if take.any():
                    a=w[take]/w[take].sum()
                    calibration.append(dict(m=m,g=g,system=f,outcome=['up','down','middle'][t],low=l/5,n=take.sum(),
                     prediction=a@probs[take,t],actual=a@Y[take,t]))
catalog=[];models=[];years=[];monthly=[];bands=[];flips=[];scores=[];calibration=[];baskets=[];sub=[];store={}
for m in ['TR','EU','USA']:
    ref=np.load('priv2/'+m+'.npz');x=ref['X'];bits=ref['bits'];gl=list(ref['groups'])
    pred=np.load('priv3/pred'+m+'.npz')
    z=pred['pq'];a=np.load('run/'+m+'20.npy',mmap_mode='r')
    ix0=pred['idx'];month=x[:,-1].astype(int);fam=x[:,2].astype(int)
    year=np.array([int(t[:4]) for t in ref['dates']])
    np.testing.assert_array_equal(a[ix0,2],x[:,1]);np.testing.assert_array_equal(a[ix0,0],month+24)
    np.testing.assert_array_equal(pred['mgr'][:,2],x[:,4])
    y=np.expm1(a[ix0,8]);pos=y>0;ok=np.isfinite(y);ex=ok&(abs(y)>=.03)
    np.save('priv3/y'+m+'.npy',y)
    labels=[];cs=[]
    for k,f in enumerate(['MSR','MGR']):
        q=z[:,k,:,1]
        cs.extend([q>=q[:,0:1],q[:,7:8]>=.5])
        signal=pred[f.lower()]
        cs.append(np.column_stack([signal[:,[i for i in range(3) if l&(1<<i)]].sum(1)>=0 for l in range(1,8)]))
        labels.extend(names(f)+['D']+['raw_'+tag for tag in names(f)[1:]])
    calls=np.column_stack(cs+[x[:,4]>=0]);labels.append('Rold')
    assert calls.shape==(len(x),33) and (calls[:,0]).all() and (calls[:,28]==calls[:,-1]).all()
    ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
    for g in ['cat','common','O_dec','O_10','A2_dec','F7','no_axes']:
        flag=bits&(1<<gl.index('cat' if g=='no_axes' else g))>0
        if g=='no_axes':flag&=~np.isin(x[:,1],pred['axes'])
        tmp=[]
        for j,basket in enumerate(ids):
            sel=flag[j];ii=np.flatnonzero(sel&ex)
            c=aggregate(ii);b=ba(c.sum(0))
            row=dict(m=m,g=g,basket=basket,n=sel.sum(),valid=(sel&ok).sum(),ext=len(ii),rise=pos[ii].sum(),**model(b))
            if basket==0:
                catalog.append(row);store[m+'_'+g]=c;detail(g,ii,c);briers(g,np.flatnonzero(sel&ok),ii)
            else:
                baskets.append(row);tmp.append(row)
        tab=pd.DataFrame(tmp)
        for tag in ['BA','BA_D','BA_MGfull','BA_Rold','M','S','R','MSR-Rold','MSR-MGR']:
            if tag=='MSR-Rold':v=tab.BA-tab.BA_Rold
            elif tag=='MSR-MGR':v=tab.BA-tab.BA_MGfull
            else:v=tab[tag]
            threshold=50 if tag.startswith('BA') else 0
            sub.append(dict(m=m,g=g,metric=tag,n=v.notna().sum(),median=v.median(),q1=v.quantile(.25),q3=v.quantile(.75),
              above=(v>threshold+1e-10).sum(),below=(v<threshold-1e-10).sum()))
    print(m,'ok',flush=True)
np.savez_compressed('priv3/conf.npz',**store)
save(baskets,'priv3/panieri.csv')
for name,v in [('catalog',catalog),('models',models),('years',years),('months',monthly),('bands',bands),('flips',flips),
 ('brier',scores),('reliability',calibration),('baskets',sub)]:save(v,'s3/'+name+'.csv')
tr=pd.DataFrame(catalog).query("m=='TR'").set_index('g')
assert abs(tr.loc['cat','BA_Rold']-55.488388)<1.e-5 and abs(tr.loc['F7','BA_Rold']-48.484848)<1.e-5
print(tr.round(2).to_string())
