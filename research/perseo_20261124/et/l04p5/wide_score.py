"""Scoring separato. Tutti i conteggi sono attribuiti al mese di arrivo."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['input','wide']:subprocess.run(['sha256sum','--quiet','-c' ,'p5/'+f+'.sha256'],check=True)
def save(x,path):pd.DataFrame(x).to_csv(path,index=False,float_format='%.10g')
def div(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def stats(v):
    tp,p,tn,n,st,harm,miss,fix,rev,hit,exact,sw,pairs=np.moveaxis(v,-1,0)
    return dict(BA=50*(div(tp,p)+div(tn,n)),H=100*div(harm,st),E=100*div(exact,rev),Ceff=100*div(fix,miss),
      stable=st,harm=harm,errors=miss,fix=fix,false=harm+fix,reversed=rev,hit=hit,exact=exact,
      T=100*div(hit,rev),F=100*div(harm+fix,st),pairs=pairs,switches=sw,tpr=100*div(tp,p),tnr=100*div(tn,n))
metrics=['BA','F','H','E'];bound=np.array([-2,0,0,0]);direction=np.array([1,-1,-1,1])
def delta(v):
    d=stats(v)
    return np.stack([d[k][...,4]-d[k][...,0] for k in metrics],-1)
def bootstrap(v):
    rng=np.random.default_rng(24075)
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
            lo,hi=np.nanquantile(a,[.025/4,1-.025/4]);leave=np.array(drops)[:,k]
            test=lambda z:z>=0 if k==3 else (z-bound[k])*direction[k]>0
            good=bool(nan<100 and test(hi if direction[k]<0 else lo) and test(leave).all() and test(est[k]))
            bands.append(dict(m=m,g=g,metric=metric,L=L,estimate=est[k],lo=lo,hi=hi,nan=nan,
                 omit24=leave[0],omit25=leave[1],omit26=leave[2],passes=good))
def group(t,w):
    if w.ndim==1:return np.bincount(t,w,minlength=34)[:,None]
    return np.stack([np.bincount(t,x,minlength=34) for x in w.T],1)
def score(sel,j,disjoint=False,scope=None):
    ix=np.flatnonzero(sel&ex);t=month[ix];pos=up[ix,None]
    key=t*(1+fam.max())+fam[ix];w=1/np.bincount(key)[key]
    w=(w/np.bincount(t,w)[t])[:,None]
    right=(calls[ix]>0)==pos
    conf=[group(t,w*z) for z in [pos&right,pos,~pos&right,~pos]]
    both=sel&(prev>=0)&sel[prev]
    if disjoint:both&=(day-day[prev]>=20)
    a=np.flatnonzero(both);chg=calls[a]!=calls[prev[a]]
    extra=[group(month[a],chg),group(month[a],np.ones(len(a)))]
    b=a[ex[a]&ex[prev[a]]]
    if scope=='regular_current':b=b[regular[b]]
    p=prev[b];t=month[b]
    st=(up[b]==up[p])[:,None];old=(calls[p]>0)==up[p,None];new=(calls[b]>0)==up[b,None]
    trans=[group(t,z) for z in [st,st&old&~new,st&~old,st&~old&new,~st,~st&(calls[b]!=calls[p]),~st&old&new]]
    v=np.stack(np.broadcast_arrays(*(conf+trans+extra)),2)
    bothright=(~st)&old&new
    lost=(bothright[:,0,None]&~bothright).sum(0);gained=(~bothright[:,0,None]&bothright).sum(0)
    assert np.array_equal(bothright.sum(0),bothright[:,0].sum()+gained-lost)
    def result(vec,sink,**props):
        d=stats(vec.sum(0))
        for k,name in enumerate(labels):sink.append(dict(m=m,g=g,method=name,**(dict(lost=lost[k],gained=gained[k]) if 'year' not in props and 'date' not in props else {}),**props,**{a:x[k] for a,x in d.items()}))
    if scope:
        if scope=='regular_current':v[:,:,:4]=np.nan;v[:,:,-2:]=np.nan
        result(v,sensitivity,scope=scope,n=sel.sum(),ext=len(ix),ext_pairs=len(b));return
    if disjoint:
        result(v,nonoverlap);return
    result(v,catalog if j==90 else individual,basket=ids[j],n=sel.sum(),valid=(ok&sel).sum(),ext=len(ix),ext_pairs=len(b))
    if j!=90:return
    health.append(dict(m=m,g=g,n=sel.sum(),active=(sel&active).sum(),ext=len(ix),active_ext=active[ix].sum(),ext_pairs=len(b),active_pairs=active[b].sum(),regular_pairs=regular[b].sum(),regular_active=(active[b]&regular[b]).sum()))
    if g in ('A2_dec','cat'):
        bootstrap(v)
        for category,take in [('stable_correct',st[:,0]&old[:,0]),('stable_wrong',st[:,0]&~old[:,0]),('reverse_correct',~st[:,0]&old[:,0]),('reverse_wrong',~st[:,0]&~old[:,0])]:
            for k,name in enumerate(labels):
                common.append(dict(m=m,g=g,method=name,group=category,n=take.sum(),right=new[take,k].sum(),
                    gained=(new[take,k]&~new[take,0]).sum(),lost=(~new[take,k]&new[take,0]).sum()))
    for yr in range(3):result(v[np.arange(34)//12==yr],annual,year=2024+yr)
    for k,date in enumerate(dates):result(v[k:k+1],monthly,date=date)
sensitivity=[];health=[];catalog=[];individual=[];annual=[];monthly=[];nonoverlap=[];bands=[];common=[]
ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
for m in ['TR','USA','EU']:
    r=np.load('priv2/'+m+'.npz');x=r['X'];bits=r['bits'];groups=list(r['groups']);dates=r['dates']
    p=np.load('priv4/'+m+'.npz');day=p['day'];prev=p['prev']
    a=np.load('privWide/'+m+'.npz');calls=a['calls'];labels=list(a['labels'])
    regular=a['regular'];active=a['s']!=0;assert labels[4]=='Geo'
    fam=x[:,2].astype(int);month=x[:,-1].astype(int)
    y=np.load('priv3/y'+m+'.npy');ok=np.isfinite(y);ex=ok&(abs(y)>=.03);up=y>0
    q=dict(np.load('privP/'+m+'_data.npz'))
    for t,i in enumerate(q['cut'][21:]):
        ix=month==t;ids0=x[ix,1].astype(int)
        yy=q['c'][i+19,ids0]/q['o'][i,ids0]-1
        yy[~(q['v'][i:i+20,ids0]>0).all(0)]=np.nan
        np.testing.assert_allclose(yy,y[ix],equal_nan=True,atol=1.e-12,rtol=0.)
    for g in ['A2_dec','cat','F7']:
        flags=(bits&(1<<groups.index(g)))!=0
        for j,sel in enumerate(flags):
            if j==90:score(sel,j)
        score(flags[-1],90,True)
        if g in ['A2_dec','cat']:
            score(flags[-1]&regular,90,scope='regular_both')
            score(flags[-1],90,scope='regular_current')
save(catalog,'p5/wide_summary.csv')
d=pd.read_csv('wide/outcomes.csv')
a=pd.read_csv('p5/outcomes.csv')
assert np.array_equal(d[['m','date']],a[['m','date']])
rec=[]
for m in ['TR','USA','EU']:
    for target,lab,pr in [('sync','changed','p_sync'),('direction','turn','p_turn')]:
        u=a[a.m==m];v=d[d.m==m];yy=u[lab];zz=v[lab];p=u[pr];q=v[pr]
        rec.append(dict(m=m,target=target,med0=(u.n/u.panel).median(),min0=(u.n/u.panel).min(),med1=(v.n/v.panel).median(),min1=(v.n/v.panel).min(),
             changed0=yy.sum(),changed1=zz.sum(),reclassified=(yy!=zz).sum(),alerts_changed=((p>=.5)!=(q>=.5)).sum(),Q_on_Q=((p-yy)**2).mean(),W_on_Q=((q-yy)**2).mean(),W_on_W=((q-zz)**2).mean(),Q_on_W=((p-zz)**2).mean()))
save(rec,'p5/coverage.csv')
print('WIDE_OK')
