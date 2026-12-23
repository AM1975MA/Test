"""Diagnosi fissata in METODI.md. Le frequenze osservate non entrano nelle previsioni."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
subprocess.run("sha256sum --quiet -c p2/locked.sha256".split(),check=True)
def blocks(seed):
    rng=np.random.default_rng(seed)
    for L in (3,6):
        ix=(rng.integers(0,34,size=(10000,(34+L-1)//L,1))+np.arange(L))%34
        ix=ix.reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34))
        np.add.at(count,(np.arange(10000)[:,None],ix),1)
        yield L,count
def ratio(a,b):return np.divide(a,b,out=np.full(np.broadcast(a,b).shape,np.nan),where=b>0)
def ci(a,n):
    x=a[np.isfinite(a)]
    if not len(x):return np.nan,np.nan,len(a)
    return *np.quantile(x,[.025/n,1-.025/n]),len(a)-len(x)
def patterns(Z,D):
    k=Z[:,:,1:].mean(2);lead=Z[:,:,3:].mean(2);peer=Z[:,:,2]
    a=k[:,:4].mean(1);b=k[:,4:].mean(1)
    r=lead[:,4:6].mean(1);s=lead[:,6:].mean(1)
    c=peer[:,4:6].mean(1);d=peer[:,6:].mean(1)
    out=np.stack([(a>=0)&(b>=0),(a>=0)&(b<0),(a<0)&(b>=0),(a<0)&(b<0),
        (r<0)&(c>=0)&(d<0),(r<0)&(c>=0)&(d>=0),(D<-.15)&(b<0),(s<0)&(d>=0)])
    assert (out[:4].sum(0)==1).all()
    return out
def metric(prefix,v):
    c=z[i,v];o=z[p,v];ok=c*y[i]>0;before=o*y[p]>0
    return {prefix+k:u for k,u in dict(harm=(before&~ok&~rev).sum(),fix=(~before&ok&~rev).sum(),
          false=((o!=c)&~rev).sum(),exact=(before&ok&rev).sum(),right_rev=(rev&ok).sum(),right=ok.sum(),changed=((o!=c)&rev).sum()).items()}
def paired(sel,flag):
    global i,p,rev
    eligible=sel&sel[prev]&(prev>=0)&ex&ex[prev]
    index=np.flatnonzero(eligible&active&flag)
    t=month[index];truth=y[index]*y[prev[index]]<0
    if len(index)==0:return
    assert (sign[index]==np.sign(y[prev[index]])).all()
    assert np.isfinite(prob[index,3:]).all()
    Z=seq[index]*sign[index,None,None]
    units=patterns(Z,D[index])
    def by(w):return np.bincount(t,w,minlength=34)
    for k,j in enumerate(units):
        i=index[j];p=prev[i];rev=truth[j]
        inside=by(j);outside=by(~j)
        a=ratio(by(j&truth),inside);b=ratio(by(~j&truth),outside)
        valid=(inside>0)&(outside>0)
        dif=np.where(valid,100*(a-b),0.)
        rec=dict(m=m,g=g,scope=scope,event=k+1,n=len(i),dates=(inside>0).sum(),paired_dates=valid.sum(),reversed=rev.sum(),stable=(~rev).sum(),
             rate=100*rev.mean() if len(i) else np.nan,other=100*truth[~j].mean() if (~j).any() else np.nan,
             paired=dif[valid].mean() if valid.any() else np.nan,**metric('S_',0),**metric('X_',13))
        ok=len(i)>=30 and valid.sum()>=10
        for L,C in groupblock:
            lo,hi,bad=ci(ratio(C@dif,C@valid),8)
            rec.update({f'lo{L}':lo,f'hi{L}':hi,f'nan{L}':bad})
            ok=ok and lo>0 and bad<100
        rec['support']=ok
        res.append(rec)
        if scope=='base':
            for date in range(34):
                timeline.append(dict(m=m,g=g,event=k+1,date=dates[date],n=inside[date],nother=outside[date],ev=a[date],other=b[date]))
    n=by(np.ones(len(t)))
    err=(prob[index]-truth[:,None])**2
    for v in range(3,len(names)):
        signal=prob[index,v]
        item=dict(m=m,g=g,scope=scope,method=names[v],n=len(index),reversed=truth.sum(),dates=(n>0).sum(),pred=signal.mean(),
                  rate=truth.mean(),brier=err[:,v].mean(),brier_month=ratio(by(err[:,v]),n)[n>0].mean(),
                  low=(signal<.35).sum(),high=(signal>.6).sum(),vsS=(z[index,v]!=z[index,0]).sum())
        risks.append(item)
    for k in ['B','ORD','G8','IG']:
        diff=by(err[:,13]-err[:,names.index(k)])
        row=dict(m=m,g=g,scope=scope,base=k,delta=diff.sum()/n.sum())
        for L,C in brierblock:
            lo,hi,bad=ci(ratio(C@diff,C@n),4)
            row.update({f'lo{L}':lo,f'hi{L}':hi,f'nan{L}':bad})
        uncertainty.append(row)
    for tag,j in [('low',prob[index,13]<.35),('middle',(prob[index,13]>=.35)&(prob[index,13]<=.6)),('high',prob[index,13]>.6),('all',np.ones(len(index),bool))]:
        i=index[j];p=prev[i];rev=truth[j]
        decisions.append(dict(m=m,g=g,scope=scope,mode=tag,n=len(i),reversed=rev.sum(),stable=(~rev).sum(),pred=prob[i,13].mean() if len(i) else np.nan,**metric('S_',0),**metric('X_',13)))
res=[];risks=[];timeline=[];uncertainty=[];decisions=[]
groupblock=list(blocks(23073));brierblock=list(blocks(23074))
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');month=r['X'][:,-1].astype(int);dates=r['dates']
    dataset=np.load('privP/'+m+'_data.npz')
    ix0=dataset['ptr'][21]
    a=np.load('privP2/'+m+'.npz');sign=a['orient'];active=a['active'];z=a['calls'];prob=a['prob'];names=list(a['labels'])
    seq=a['seq'][ix0:];D=a['shift'][ix0:]
    prev=np.load('priv4/'+m+'.npz')['prev']
    y=np.load('priv3/y'+m+'.npy');ex=np.isfinite(y)&(np.abs(y)>=.03)
    for g in ['A2_dec','cat']:
        sel=r['bits'][-1]&(1<<list(r['groups']).index(g))!=0
        for scope,flag in [('base',np.ones(len(prev),bool)),('regular',a['regular'])]:paired(sel,flag)
for f,rows in [('events',res),('brier',risks),('delta',uncertainty),('decisions',decisions),('event_dates',timeline)]:
    pd.DataFrame(rows).to_csv(('privP2/' if f=='event_dates' else 'p2/')+f+'.csv',index=False,float_format='%.10g')
print('PATTERNS_OK')
