from select10 import *
from scipy.stats import rankdata
def div(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def auc(y,x):
    n=y.sum();m=len(y)-n
    if not n*m:return np.full(x.shape[1],np.nan)
    return (rankdata(x,axis=0)[y].sum(0)-n*(n+1)/2)/(n*m)
def stats(a):
    s=a[...,:9].reshape(*a.shape[:-1],3,3);v=s.sum(-1);c=s.sum(-2)
    hit=s[...,0,0]+s[...,2,2];wrong=s[...,0,2]+s[...,2,0]
    ev=v[...,0]+v[...,2];calls=c[...,0]+c[...,2];n=v.sum(-1)
    return dict(BA=div(np.diagonal(s,axis1=-1,axis2=-2),v).mean(-1),Brier=div(a[...,9],n),
       negR=div(s[...,0,0],v[...,0]),posR=div(s[...,2,2],v[...,2]),
       negP=div(s[...,0,0],c[...,0]),posP=div(s[...,2,2],c[...,2]),
       signedRecall=div(hit,ev),signedPrecision=div(hit,calls),opposite=div(wrong,ev),
       missed=div(ev-hit-wrong,ev),falseRate=div(calls-hit-wrong,calls),
       calls=div(calls,n),signIfDetected=div(hit,hit+wrong),eventBrier=div(a[...,10],n),
       signBrier=div(a[...,11],a[...,12]),signAcc=div(a[...,13],a[...,12]),signLL=div(a[...,14],a[...,12]),
       eventAUC=div(a[...,15],a[...,16]),signAUC=div(a[...,17],a[...,18]),
       eventMonths=a[...,16],signMonths=a[...,18],signBias=div(a[...,19],a[...,12]))
def contrast(a):
    s=stats(a);x=s['signAUC'];b=s['signBrier']
    return dict(AUCvs9=x[...,0]-x[...,5],AUCvs50=x[...,0]-.5,Briervs9=b[...,5]-b[...,0],
        BriervsShuffle=b[...,1]-b[...,0],BriervsInit=b[...,2]-b[...,0],
        Recallvs9=s['signedRecall'][...,0]-s['signedRecall'][...,5],
        Precisionvs9=s['signedPrecision'][...,0]-s['signedPrecision'][...,5])
def bootstrap(a):
    base=contrast(a.sum(0));omit=[contrast(a[np.arange(34)//12!=z].sum(0)) for z in range(3)]
    for L in (3,6):
        rng=np.random.default_rng(814+L)
        idx=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34));np.add.at(count,(np.arange(10000)[:,None],idx),1)
        draws=contrast((count@a.reshape(34,-1)).reshape(10000,*a.shape[1:]))
        for k,b in draws.items():
            lo,hi=np.nanquantile(b,[.025/7,1-.025/7]);oo=[x[k] for x in omit];undef=sum(~np.isfinite(b))
            bands.append(dict(area=m,metric=k,L=L,adv=base[k],lo=lo,hi=hi,undefined=undef,omit24=oo[0],omit25=oo[1],omit26=oo[2],
                              passes=int(lo>0 and undef<100 and min(oo)>0)))
def calc(mask,idx):
    # For baskets only the two pre-specified competitors are needed.
    main=idx==90;models=names if main else ['P10','P9'];nmod=len(models)
    sel=np.array([names.index(k) for k in models])
    valid=mask&(y>=0)
    t=month[valid];u=y[valid];h=label[valid][:,sel];p=prob[valid][:,sel]
    z=u[:,None]*3+h
    day=np.bincount((t[:,None]*9*nmod+np.arange(nmod)*9+z).ravel(),minlength=34*9*nmod).reshape(34,nmod,9)
    den=np.bincount(t,minlength=34)
    mat=np.zeros((34,nmod,20));mat[:,:,:9]=day/den.clip(1)[:,None,None]
    pp=p[:,:,2]/(p[:,:,2]+p[:,:,0]);ee=1-p[:,:,1];Y=np.eye(3)[u];e=u!=1;up=u==2
    for j in np.flatnonzero(den):
        ix=slice(starts[j],starts[j+1]) if main and g=='cat' else (t==j)
        assert np.all(t[ix]==j) and len(t[ix])==den[j]
        a=mat[j];a[:,9]=((p[ix]-Y[ix,None])**2).sum(2).mean(0)
        a[:,10]=((ee[ix]-e[ix,None])**2).mean(0)
        ec=e[ix];zz=pp[ix][ec];uu=up[ix][ec];aa=auc(ec,ee[ix])
        if np.isfinite(aa).all():a[:,15]=aa;a[:,16]=1
        if len(uu):
            a[:,11]=((zz-uu[:,None])**2).mean(0);a[:,12]=1;a[:,13]=((zz>.5)==uu[:,None]).mean(0)
            a[:,14]=-np.log(np.where(uu[:,None],zz,1-zz).clip(1e-12)).mean(0)
            a[:,19]=(zz-uu[:,None]).mean(0)
            aa=auc(uu,zz)
            if np.isfinite(aa).all():a[:,17]=aa;a[:,18]=1
    if main and g=='cat':bootstrap(mat)
    for i,k in enumerate(models):
        base=dict(area=m,scope=g,model=k)
        line=dict(**base,n=len(t),extremes=sum(e),**stats(mat[:,i].sum(0)))
        if not main:
            baskets.append(dict(basket=idx,**line));continue
        summary.append(line)
        conf.append(dict(**base,**dict(zip(keys,day[:,i].sum(0)))))
        for subset,js in periods.items():
            periods_out.append(dict(**base,period=subset,months=len(js),n=den[js].sum(),**stats(mat[js,i].sum(0))))
        if g=='cat':
            for j in range(34):
                a=mat[j,i];monthly.append(dict(**base,date=q['dates'][j+21],n=den[j],**dict(zip(keys,day[j,i])),
                     signBrier=a[11] if a[12] else np.nan,signAcc=a[13] if a[12] else np.nan,signAUC=a[17] if a[18] else np.nan,eventAUC=a[15] if a[16] else np.nan))
def tickers():
    end=q['cut'][-1]-19;Y=q['y'][:end];ta=(Y>=0).sum(0);tb=((Y==0)|(Y==2)).sum(0)
    for i in np.unique(ids):
        mask=ids==i;v=mask&(y>=0);dn=v&(y==0);up=v&(y==2);ev=up|dn
        rec=dict(area=m,ticker=r['names'][i],train_A=ta[i],train_B=tb[i],previsioni=mask.sum(),esiti=v.sum(),ribassi=dn.sum(),rialzi=up.sum())
        for k in ('P9','P10','Fixed9'):
            h=label[:,names.index(k)];t=prob[ev,names.index(k)];s=t[:,2]/(t[:,2]+t[:,0])
            rec.update({k+'_ribassi_colti':(dn&(h==0)).sum(),k+'_rialzi_colti':(up&(h==2)).sum(),
              k+'_opposti':(ev&(h!=1)&(h!=y)).sum(),k+'_persi':(ev&(h==1)).sum(),k+'_falsi':(v&(y==1)&(h!=1)).sum()})
            if k!='Fixed9':
                rec[k+'_Brier_segno']=((s-up[ev])**2).mean() if len(s) else np.nan
        detail.append(rec)
    coverage.append(dict(area=m,tickers=len(np.unique(ids)),n=len(y),valid=sum(y>=0),trainA=ta.sum(),trainB=tb.sum(),trainDown=(Y==0).sum(),trainUp=(Y==2).sum()))
if __name__=='__main__':
    subprocess.run(['sha256sum','-c','--quiet','p10/locked.sha256','p10/input.sha256','p10/paths.sha256'],check=True)
    keys='nn nc np cn cc cp pn pc pp'.split()
    periods_out=[];summary=[];conf=[];monthly=[];baskets=[];detail=[];bands=[];coverage=[]
    for m in areas:
        a=load('priv10/'+m+'_locked.npz');q=load('priv9/'+m+'.npz');r=load('priv2/'+m+'.npz')
        month=a['month'];ids=a['ids'];names=list(a['names']);prob=a['p'];label=a['label'];y=q['y'][q['cut'][21:][month],ids]
        assert np.array_equal(ids,r['X'][:,1]) and np.array_equal(month,r['X'][:,-1]) and np.all(np.diff(month)>=0)
        starts=np.r_[0,np.cumsum(np.bincount(month[y>=0],minlength=34))]
        keep=[];days=q['cut'][21:]
        for j,d in enumerate(days):
            if not keep or d>=days[keep[-1]]+20:keep.append(j)
        periods={str(2024+i):np.flatnonzero(np.arange(34)//12==i) for i in range(3)}
        periods['disjoint']=keep
        tickers()
        for g in ('cat','A2_dec'):
            flags=(r['bits']&(1<<list(r['groups']).index(g)))!=0
            if g=='cat':assert flags[-1].all()
            calc(flags[-1],90)
            for i,mask in enumerate(flags[:-1]):calc(mask,i)
    for f,data in [('summary',summary),('confusion',conf),('bands',bands),('periods',periods_out),('coverage',coverage)]:write(data,f)
    for m in areas:write([x for x in monthly if x['area']==m],'months_'+m)
    b=pd.DataFrame(baskets);b.to_csv('priv10/baskets.csv',index=False,float_format='%.12g')
    out=[]
    for (m,g),d in b.groupby(['area','scope']):
        t,u=[d[d.model==k].set_index('basket') for k in ['P10','P9']]
        a=t.signAUC>u.signAUC;c=t.signBrier<u.signBrier;v=t.signedRecall>u.signedRecall;w=t.signedPrecision>u.signedPrecision
        out.append(dict(area=m,scope=g,n=len(t),auc=a.sum(),brier=c.sum(),both=(a&c).sum(),recall=v.sum(),precision=w.sum(),joint=(a&c&v&w).sum()))
    write(out,'baskets')
    pd.DataFrame(detail).to_csv('Perseo_L04P10_ticker.csv',sep=';',decimal=',',float_format='%.9g',index=False,encoding='utf-8-sig')
    print('SCORED')
