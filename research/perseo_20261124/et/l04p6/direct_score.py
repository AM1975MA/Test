"""P6 supplement, exploratory only. PMA compared with S and simultaneous bands over six variants."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['input','locked','test','direct']:subprocess.run(['sha256sum','--quiet','-c','p6/'+f+'.sha256'],check=True)
def save(x,path):pd.DataFrame(x).to_csv(path,index=False,float_format='%.10g')
def div(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def stats(v):
    tp,p,tn,n,st,harm,miss,fix,rev,hit,exact,sw,pairs=np.moveaxis(v,-1,0)
    return dict(BA=50*(div(tp,p)+div(tn,n)),H=100*div(harm,st),E=100*div(exact,rev),Ceff=100*div(fix,miss),
      stable=st,harm=harm,errors=miss,fix=fix,false=harm+fix,reversed=rev,hit=hit,exact=exact,
      T=100*div(hit,rev),F=100*div(harm+fix,st),pairs=pairs,switches=sw,tpr=100*div(tp,p),tnr=100*div(tn,n))
metrics=['BA','F','H','E'];bound=np.array([-2,0,0,0]);direction=np.array([1,-1,-1,1])
def delta(v,method_idx):
    d=stats(v)
    return np.stack([d[k][...,method_idx]-d[k][...,0] for k in metrics],-1)
def bootstrap(v,method_idx,K):
    rng=np.random.default_rng(24076)
    est=delta(v.sum(0),method_idx);drops=[]
    for year in range(3):
        keep=np.arange(34)//12!=year
        c=v.copy();c[~keep,:,:4]=0
        c[~(keep&np.r_[False,keep[:-1]]),:,4:]=0
        drops.append(delta(c.sum(0),method_idx))
    for L in (3,6):
        starts=rng.integers(0,34,size=(10000,(34+L-1)//L))
        ix=((starts[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34))
        np.add.at(count,(np.arange(10000)[:,None],ix),1)
        draws=delta((count@v.reshape(34,-1)).reshape(10000,*v.shape[1:]),method_idx)
        for k,metric in enumerate(metrics):
            a=draws[:,k];nan=np.isnan(a).sum()
            lo,hi=np.nanquantile(a,[.025/K,1-.025/K]);leave=np.array(drops)[:,k]
            test=lambda z:z>=0 if k==3 else (z-bound[k])*direction[k]>0
            good=bool(nan<100 and test(hi if direction[k]<0 else lo) and test(leave).all() and test(est[k]))
            bands.append(dict(method=labels[method_idx],K=K,m=m,g=g,metric=metric,L=L,estimate=est[k],lo=lo,hi=hi,nan=nan,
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
        bootstrap(v,5,4)
        for model in range(3,9):bootstrap(v,model,24)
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
    a=np.load('privD/'+m+'.npz');calls=a['calls'];labels=list(a['labels'])
    regular=a['regular'];active=a['s']!=0;assert labels[5]=='PMA'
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
            if g!='F7' or j==90:score(sel,j)
        score(flags[-1],90,True)
        if g in ['A2_dec','cat']:
            score(flags[-1]&regular,90,scope='regular_both')
            score(flags[-1],90,scope='regular_current')
save(individual,'privD/panieri.csv');save(monthly,'privD/periodi.csv')
for name,v in [('summary',catalog),('annual',annual),('disjoint',nonoverlap),('bands',bands),('common',common),('sensitivity',sensitivity),('health',health)]:
    save(v,'p6/direct_'+name+'.csv')
x=pd.DataFrame(individual);summ=[]
for (m,g),z in x.groupby(['m','g']):
    group=z.set_index(['method','basket'])
    for method in labels:
        hh=group.loc[method];orig=group.loc['S']
        dif=hh[metrics]-orig[metrics];avail=dif.dropna()
        flag=((avail.BA>-2)&(avail.F<0)&(avail.H<0)&(avail.E>=0)).to_numpy()
        rec=dict(m=m,g=g,method=method,n=len(avail),meet=flag.sum(),strict=(flag&(hh.loc[avail.index,'lost'].to_numpy()==0)).sum(),noLoss=(hh.lost==0).sum())
        for key,d in zip(metrics,direction):
            v=hh[key].dropna();t=dif[key].dropna()
            rec.update({key:v.median() if len(v) else np.nan,'d'+key:t.median() if len(t) else np.nan,
                  'n'+key:len(t),'better'+key:((t*d)>0).sum()})
        summ.append(rec)
save(summ,'p6/direct_baskets.csv')
old=pd.read_csv('p6/summary.csv')
for row in catalog:
    if row['method'] not in ['S','StopV3','Prop']:continue
    q=old[(old.m==row['m'])&(old.g==row['g'])&(old.method==row['method'])].iloc[0]
    for k,h in [('BA','BA'),('reversed','reversed'),('hit','hit'),('false','false'),('exact','exact'),('harm','harm')]:
        np.testing.assert_allclose(row[k],q[h],atol=1e-7,equal_nan=True)
print(pd.DataFrame(catalog).query("g=='A2_dec'")[['m','method','BA','false','harm','fix','exact','F','H','E']].round(5).to_string(index=False))







df=pd.read_csv("priv6/by_date.csv")
events=pd.concat([pd.read_csv("p6/events_"+m+".csv") for m in ['TR','USA','EU']])
df=df.merge(events[['m','ticker','date','start']],on=['m','ticker','date'],how='left',validate='many_to_one')
report=[]
for keys,frame in df.groupby(['m','g','ticker','scope']):
    rec=dict(zip(['m','g','ticker','scope'],keys))
    for k,t in [('all',frame),('up',frame[frame.start=='up']),('down',frame[frame.start=='down'])]:
        b=t[t.signal==0];s=t[t.signal==1]
        r=dict(**rec,prior=k,signals=len(s),controls=len(b),signal=s.rate.mean(),control=b.rate.mean())
        if min(len(s),len(b))>=2:
            contrasts=[s[s.date!=dt].rate.mean()-b[b.date!=dt].rate.mean() for dt in t.date]
            r.update(min_omit=min(contrasts),max_omit=max(contrasts))
        report.append(r)
save(report,'p6/split.csv')


