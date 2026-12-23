"""Scoring separato. Tutti i conteggi sono attribuiti al mese di arrivo."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['input','locked']:subprocess.run(['sha256sum','--quiet','-c','s5/'+f+'.sha256'],check=True)
def save(x,path):pd.DataFrame(x).to_csv(path,index=False,float_format='%.10g')
def div(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def stats(v):
    tp,p,tn,n,st,harm,miss,fix,rev,hit,exact,lp,li,lc,sw,pairs=np.moveaxis(v,-1,0)
    return dict(BA=50*(div(tp,p)+div(tn,n)),H=100*div(harm,st),E=100*div(exact,rev),Ceff=100*div(fix,miss),
      Brier=div(lp+li+lc,st+rev),BP=div(lp,st+rev),BI=div(li,st+rev),BC=div(lc,st+rev),
      stable=st,harm=harm,errors=miss,fix=fix,false=harm+fix,reversed=rev,hit=hit,exact=exact,
      T=100*div(hit,rev),F=100*div(harm+fix,st),pairs=pairs,switches=sw,tpr=100*div(tp,p),tnr=100*div(tn,n))
metrics=['BA','H','E','Ceff','Brier'];bound=np.array([-2,0,-5,-5,0]);direction=np.array([1,-1,1,1,-1])
def delta(v):
    d=stats(v)
    return np.stack([d[k][...,3]-d[k][...,0] for k in metrics],-1)
def bootstrap(v):
    rng=np.random.default_rng(17209)
    est=delta(v.sum(0));drops=[]
    for year in range(3):
        keep=np.arange(34)//12!=year
        c=v.copy();c[~keep,:,:4]=0
        c[~(keep&np.r_[False,keep[:-1]]),:,4:]=0
        drops.append(delta(c.sum(0)))
    for L in (3,6):
        starts=rng.integers(0,34,size=(10000,(34+L-1)//L))
        ix=((starts[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34))
        np.add.at(count,(np.arange(10000)[:,None],ix),1)
        draws=delta((count@v.reshape(34,-1)).reshape(10000,*v.shape[1:]))
        for k,metric in enumerate(metrics):
            a=draws[:,k];nan=np.isnan(a).sum()
            lo,hi=np.nanquantile(a,[.005,.995]);leave=np.array(drops)[:,k]
            test=lambda z:(z-bound[k])*direction[k]>0
            good=bool(nan<100 and test(hi if direction[k]<0 else lo) and test(leave).all() and test(est[k]))
            bands.append(dict(m=m,g=g,metric=metric,L=L,estimate=est[k],lo=lo,hi=hi,nan=nan,
                 omit24=leave[0],omit25=leave[1],omit26=leave[2],passes=good))
def group(t,w):
    if w.ndim==1:return np.bincount(t,w,minlength=34)[:,None]
    return np.stack([np.bincount(t,x,minlength=34) for x in w.T],1)
def score(sel,j,disjoint=False):
    ix=np.flatnonzero(sel&ex);t=month[ix];pos=up[ix,None]
    key=t*(1+fam.max())+fam[ix];w=1/np.bincount(key)[key]
    w=(w/np.bincount(t,w)[t])[:,None]
    right=(calls[ix]>0)==pos
    conf=[group(t,w*z) for z in [pos&right,pos,~pos&right,~pos]]
    both=sel&(prev>=0)&sel[prev]
    if disjoint:both&=(day-day[prev]>=20)
    a=np.flatnonzero(both);chg=calls[a]!=calls[prev[a]]
    extra=[group(month[a],chg),group(month[a],np.ones(len(a)))]
    b=a[ex[a]&ex[prev[a]]];p=prev[b];t=month[b]
    st=(up[b]==up[p])[:,None];old=(calls[p]>0)==up[p,None];new=(calls[b]>0)==up[b,None]
    changes=old!=new
    trans=[group(t,z) for z in [st,st&old&~new,st&~old,st&~old&new,~st,~st&(calls[b]!=calls[p]),~st&old&new]]
    truth=np.column_stack([st&old[:,:1],~st,st&~old[:,:1]])
    losses=(events[b]-truth[:,None,:])**2
    loss=[np.column_stack([group(t,z),np.full((34,3),np.nan)]) for z in losses.transpose(2,0,1)]
    v=np.stack(np.broadcast_arrays(*(conf+trans+loss+extra)),2)
    def result(vec,sink,**props):
        d=stats(vec.sum(0))
        for k,name in enumerate(labels):sink.append(dict(m=m,g=g,method=name,**props,**{a:x[k] for a,x in d.items()}))
    if disjoint:
        result(v,nonoverlap);return
    result(v,catalog if j==90 else individual,basket=ids[j],n=sel.sum(),valid=(ok&sel).sum(),ext=len(ix),ext_pairs=len(b),known=seen[b].sum())
    if j!=90:return
    if g=='A2_dec':
        bootstrap(v)
        for k in range(3):
            for h in range(4):
                pr=events[b,h,k]
                for l in range(5):
                    take=np.minimum((pr*5).astype(int),4)==l
                    if take.sum():cal.append(dict(m=m,method=labels[h],event='PIC'[k],lower=l/5,n=take.sum(),forecast=pr[take].mean(),observed=truth[take,k].mean()))
        for category,take in [('stable_correct',st[:,0]&old[:,0]),('stable_wrong',st[:,0]&~old[:,0]),('reverse_correct',~st[:,0]&old[:,0]),('reverse_wrong',~st[:,0]&~old[:,0])]:
            for k,name in enumerate(labels):
                common.append(dict(m=m,method=name,group=category,n=take.sum(),right=new[take,k].sum(),
                    gained=(new[take,k]&~new[take,0]).sum(),lost=(~new[take,k]&new[take,0]).sum()))
    for yr in range(3):result(v[np.arange(34)//12==yr],annual,year=2024+yr)
    for k,date in enumerate(dates):result(v[k:k+1],monthly,date=date)
catalog=[];individual=[];annual=[];monthly=[];nonoverlap=[];bands=[];common=[];cal=[]
ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');x=r['X'];bits=r['bits'];groups=list(r['groups']);dates=r['dates']
    p=np.load('priv4/'+m+'.npz');day=p['day'];prev=p['prev']
    a=np.load('priv5/'+m+'.npz');calls=a['calls'];labels=list(a['labels']);events=a['events'];seen=a['seen']
    fam=x[:,2].astype(int);month=x[:,-1].astype(int)
    y=np.load('priv3/y'+m+'.npy');ok=np.isfinite(y);ex=ok&(abs(y)>=.03);up=y>0
    for g in ['A2_dec','cat','common','O_dec','O_10','F7']:
        flags=(bits&(1<<groups.index(g)))!=0
        for j,sel in enumerate(flags):score(sel,j)
        score(flags[-1],90,True)
save(individual,'priv5/panieri.csv');save(monthly,'priv5/periodi.csv')
for name,v in [('summary',catalog),('annual',annual),('disjoint',nonoverlap),('bands',bands),('common',common),('calibration',cal)]:
    save(v,'s5/'+name+'.csv')
x=pd.DataFrame(individual);summ=[]
for (m,g),z in x.groupby(['m','g']):
    group=z.set_index(['method','basket'])
    for method in labels:
        hh=group.loc[method];orig=group.loc['S']
        dif=hh[metrics]-orig[metrics];avail=dif.dropna()
        flag=((avail.to_numpy()-bound)*direction>0).all(1)
        rec=dict(m=m,g=g,method=method,n=len(avail),meet=flag.sum())
        for key,d in zip(metrics,direction):
            v=hh[key].dropna();t=dif[key].dropna()
            rec.update({key:v.median() if len(v) else np.nan,'d'+key:t.median() if len(t) else np.nan,
                  'n'+key:len(t),'better'+key:((t*d)>0).sum()})
        summ.append(rec)
save(summ,'s5/baskets.csv')
old=pd.read_csv('s4/summary.csv')
for row in catalog:
    if row['method'] not in ['S','H20']:continue
    q=old[(old.m==row['m'])&(old.g==row['g'])&(old.method==row['method'])].iloc[0]
    for k,h in [('BA','BA'),('ext_pairs','ext_pairs'),('reversed','reversed'),('hit','hit'),('false','false'),('exact','both_right')]:
        np.testing.assert_allclose(row[k],q[h],atol=1e-7,equal_nan=True)
print(pd.DataFrame(catalog).query("g=='A2_dec'")[['m','method','BA','harm','fix','errors','exact','H','E','Ceff','Brier']].round(5).to_string(index=False))
