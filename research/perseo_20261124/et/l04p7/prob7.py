from data7 import *
check('input','data','paths','tree','locked','alt')
subprocess.run(['sha256sum','--quiet','-c','p6/test.sha256'],check=True)
results=[];cal=[];steps=[];bands=[];learn=[];oos=[];scores=[]
for m in areas:
    a=dict(np.load('priv7/out_'+m+'.npz'));r=dict(np.load('priv2/'+m+'.npz'))
    s=a['s'];gates=a['gate'];t=r['X'][:,-1].astype(int);dates=r['dates']
    y=np.load('priv3/y'+m+'.npy');valid=(abs(y)>=.03)&(s!=0);Y=(s*y<0).astype(float)
    names=list(a['models'])+['Alt','C4','C8','C44','C4D4','D8','Solo','Media']
    P=np.c_[a['prob'],np.load('priv7/'+m+'alt.npy')]
    assert np.array_equal(np.isfinite(P).all(1),s!=0)
    sel=(r['bits'][-1]&(1<<list(r['groups']).index('A2_dec')))!=0
    for scope,h in [('all',np.ones(len(t),bool)),('A2',sel),('gate',gates),('A2gate',sel&gates)]:
        take=h&valid;u=t[take];p=P[take];z=Y[take];w=1/np.bincount(u)[u];w/=w.sum()
        errors=(p-z[:,None])**2;br=w@errors
        daily=np.full((34,len(names)),np.nan)
        for i in np.unique(u):daily[i]=errors[u==i].mean(0)
        ref=daily[:,5]
        for j,k in enumerate(names):
            q=p[:,j];diff=daily[:,j]-ref
            rec=dict(m=m,scope=scope,model=k,n=len(z),dates=len(np.unique(u)),turns=sum(z),pred=w@q,actual=w@z,brier=br[j],delta=br[j]-br[5],wins=sum(diff<0))
            for year in range(3):
                rec['b'+str(24+year)]=np.nanmean(daily[np.arange(34)//12==year,j])
                rec['omit'+str(24+year)]=np.nanmean(diff[np.arange(34)//12!=year])
            results.append(rec)
            for lo,hi in zip([0,.1,.15,.2,.25,.4,.5,.6,.75],[.1,.15,.2,.25,.4,.5,.6,.75,1.01]):
                b=(q>=lo)&(q<hi)
                if b.any():cal.append(dict(m=m,scope=scope,model=k,lo=lo,hi=hi,n=b.sum(),dates=len(set(u[b])),turns=z[b].sum(),prob=np.average(q[b],weights=w[b]),actual=np.average(z[b],weights=w[b])))
            for i in np.unique(u):steps.append(dict(m=m,scope=scope,model=k,date=dates[i],n=sum(u==i),actual=z[u==i].mean(),pred=q[u==i].mean(),brier=daily[i,j],delta=diff[i]))
        rng=np.random.default_rng(7447)
        for L in (3,6):
            starts=rng.integers(0,34,size=(10000,(34+L-1)//L));ix=((starts[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
            for j,k in enumerate(names[:5]):
                d=daily[:,j]-ref
                with np.errstate(invalid='ignore',divide='ignore'):
                    tmp=d[ix];boot=np.nansum(tmp,1)/np.isfinite(tmp).sum(1)
                lo,hi=np.nanquantile(boot,[.005,.995]);na=sum(~np.isfinite(boot))
                omit=[np.nanmean(d[np.arange(34)//12!=i]) for i in range(3)]
                bands.append(dict(m=m,scope=scope,L=L,model=k,delta=br[j]-br[5],lo=lo,hi=hi,undefined=na,passes=na<100 and hi<0 and max(omit)<0))
    c=pd.read_csv('priv7/choices_'+m+'.csv');v=pd.read_csv('priv7/curves_'+m+'.csv')
    for k in names[:13]:
        h=c[c.model==k];d=h.merge(v,left_on=['date','choice','lr'],right_on=['date','arch','lr'])
        learn.append(dict(m=m,model=k,choices=' / '.join(str(a)+'='+str(b) for a,b in h.choice.value_counts().items()),epochs=h.epochs.median(),ep1=sum(h.epochs==1),epmax=h.epochs.max(),slow=sum(h.lr==.003),fast=sum(h.lr==.01),brier=h.val.mean(),seedgap=h.seedgap.mean(),zero=sum(h.threshold==0),positive=sum(h.threshold>0),train0=d.train0.mean(),trainBest=d.train.mean(),train24=d.train24.mean(),val1=d.val1.mean(),valBest=d.val_x.mean(),val24=d.val24.mean(),overfit=sum((d.train24<d.train)&(d.val24>d.val_x)),stopped=sum(d.stop<24)))
    for k in names[6:13]:
        obj=dict(np.load('priv7/'+m+'_'+k+'.npz'))
        data=dict(np.load('priv7/data_'+m+'.npz'));rows=data['row'][data['j']>=21]
        mask=valid[rows];u=t[rows[mask]];w=1/np.bincount(u)[u];w/=w.sum()
        for l,lr in enumerate([.003,.01]):
            p=obj['pred'][data['j']>=21,l][mask];b=w@((p-Y[rows[mask],None])**2)
            for i,z in enumerate(b):oos.append(dict(m=m,arch=k,lr=lr,epoch=i+1,brier=z))
for n,rows in [('probability',results),('calibration',cal),('errors',steps),('probands',bands),('learning',learn),('posthoc',oos)]:save(rows,'p7/'+n)
