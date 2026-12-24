from daily import *
check('input','data','paths','locked')
def ratio(a,b):return np.divide(a,b,out=np.full(np.broadcast(a,b).shape,np.nan),where=b>0)
def metrics(x):
    z=x[...,:9].reshape(*x.shape[:-1],3,3);n=z.sum((-1,-2))
    t=z.sum(-1);pred=z.sum(-2);tp=np.diagonal(z,axis1=-2,axis2=-1)
    rec=ratio(tp,t);prec=ratio(tp,pred);prev=ratio(t,n[...,None])
    e=z[...,0,0]+z[...,2,2];wrong=z[...,0,2]+z[...,2,0]
    detected=e+wrong;actual=t[...,0]+t[...,2];calls=pred[...,0]+pred[...,2]
    loss=ratio(x[...,9],n)
    return dict(BA=rec.mean(-1),F1=ratio(2*tp,t+pred).mean(-1),acc=ratio(tp.sum(-1),n),Brier=loss,
        LL=ratio(x[...,10],n),negR=rec[...,0],negP=prec[...,0],negPrev=prev[...,0],
        midR=rec[...,1],midP=prec[...,1],posR=rec[...,2],posP=prec[...,2],posPrev=prev[...,2],
        eventRecall=ratio(detected,actual),eventPrecision=ratio(detected,calls),
        signIfDetected=ratio(e,detected),signedRecall=ratio(e,actual),signedPrecision=ratio(e,calls),
        signedWrong=ratio(wrong,actual),signedMiss=ratio(actual-detected,actual),called=ratio(calls,n),
        eventBrier=ratio(x[...,11],n),directionBA=.5*(ratio(x[...,12],t[...,0])+ratio(x[...,13],t[...,2])))
def tests(x):
    a=metrics(x);i=names.index('G');d=names.index('D');u=names.index('U')
    return dict(BA=a['BA'][...,i]-1/3,Brier=a['Brier'][...,0]-a['Brier'][...,i],
      negR=a['negR'][...,i]-1/3,posR=a['posR'][...,i]-1/3,
      negP=a['negP'][...,i]-a['negPrev'][...,i],posP=a['posP'][...,i]-a['posPrev'][...,i],
      GvsInit=a['Brier'][...,names.index('Init')]-a['Brier'][...,i],
      GvsP=a['Brier'][...,names.index('P')]-a['Brier'][...,i],
      GvsD_BA=a['BA'][...,i]-a['BA'][...,d],GvsD_Brier=a['Brier'][...,d]-a['Brier'][...,i],
      GvsU_BA=a['BA'][...,i]-a['BA'][...,u],GvsU_Brier=a['Brier'][...,u]-a['Brier'][...,i])
def robust(a):
    point=tests(a.sum(0));omit=[tests(a[np.arange(34)//12!=z].sum(0)) for z in range(3)]
    for L in (3,6):
        rng=np.random.default_rng(814+L)
        idx=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
        count=np.zeros((10000,34));np.add.at(count,(np.arange(10000)[:,None],idx),1)
        draws=tests((count@a.reshape(34,-1)).reshape(10000,*a.shape[1:]))
        for i,(k,b) in enumerate(draws.items()):
            lo,hi=np.nanquantile(b,[.025/12,1-.025/12]) if np.isfinite(b).any() else (np.nan,np.nan)
            miss=(~np.isfinite(b)).sum();oo=[x[k] for x in omit]
            bands.append(dict(area=m,scope=g,L=L,metric=k,primary=int(i<12),estimate=point[k],lo=lo,hi=hi,undefined=miss,
                      omit24=oo[0],omit25=oo[1],omit26=oo[2],passes=int(lo>0 and miss<100 and np.all(np.array(oo)>0))))
def group(t,v):return np.bincount(t,weights=v,minlength=34)
def evaluate(mask,basket):
    ix=np.flatnonzero(mask&(y>=0));t=month[ix];target=y[ix];den=np.bincount(t,minlength=34)
    if not len(t):return
    w=1/den[t];w=w/w.sum();Z=np.eye(3)[target];matrix=[]
    for i,k in enumerate(names):
        P=prob[ix,i];h=label[ix,i]
        z=target*3+h;counts=np.bincount(z,minlength=9)
        daily=np.bincount(t*9+z,minlength=306).reshape(34,9)
        b=((P-Z)**2).sum(1);ll=-np.log(P[np.arange(len(t)),target].clip(1e-12))
        eb=(P[:,1]-(target==1))**2
        a=np.column_stack([daily,group(t,b),group(t,ll),group(t,eb),group(t,(target==0)&(P[:,0]>=P[:,2])),group(t,(target==2)&(P[:,2]>P[:,0]))])/den.clip(1)[:,None]
        matrix.append(a);vals={key:float(v) for key,v in metrics(a.sum(0)).items()}
        rec=dict(area=m,scope=g,basket=basket,model=k,n=len(ix),months=sum(den>0),**vals)
        if basket!=90:
            baskets.append(rec);continue
        summary.append(dict(**rec,eligible=mask.sum(),missing=mask.sum()-len(ix)))
        conf.append(dict(area=m,scope=g,model=k,**dict(zip(['nn','nc','np','cn','cc','cp','pn','pc','pp'],counts))))
        arg=P.argmax(1);plain=np.bincount(target*3+arg,weights=w,minlength=9)
        plain=metrics(np.r_[plain,np.zeros(5)])
        simple.append(dict(area=m,scope=g,model=k,**{v:plain[v] for v in ['BA','F1','negP','negR','posP','posR','acc']}))
        for yr in range(3):
            use=np.arange(34)//12==yr
            annual.append(dict(area=m,scope=g,model=k,year=2024+yr,n=den[use].sum(),**metrics(a[use].sum(0))))
        for j in range(3):
            for bin in range(10):
                take=np.minimum((P[:,j]*10).astype(int),9)==bin
                if take.any():cal.append(dict(area=m,scope=g,model=k,cls=j,low=bin/10,n=take.sum(),weight=w[take].sum(),
                    forecast=np.average(P[take,j],weights=w[take]),observed=np.average(Z[take,j],weights=w[take])))
    if basket==90:
        arr=np.stack(matrix,1);robust(arr)
        days=q['cut'][21:];keep=[]
        for j,d in enumerate(days):
            if not keep or d>=days[keep[-1]]+20:keep.append(j)
        for k,name in enumerate(names):
            disjoint.append(dict(area=m,scope=g,model=name,dates=len(keep),**metrics(arr[keep,k].sum(0))))
        np.save('priv9/'+m+'_'+g+'_dates.npy',arr)
summary=[];baskets=[];conf=[];bands=[];annual=[];cal=[];simple=[];disjoint=[]
for m in areas:
    a=load('priv9/'+m+'_locked.npz');q=load('priv9/'+m+'.npz');r=load('priv2/'+m+'.npz')
    month=a['month'];names=list(a['names']);prob=a['p'];label=a['label'];y=q['y'][q['cut'][21:][month],a['ids']]
    assert np.array_equal(a['ids'],r['X'][:,1]) and np.array_equal(month,r['X'][:,-1])
    for g in ['cat','A2_dec']:
        flags=(r['bits']&(1<<list(r['groups']).index(g)))!=0
        evaluate(flags[-1],90)
        for i,mask in enumerate(flags[:-1]):evaluate(mask,i)
for f,data in [('summary',summary),('confusion',conf),('bands',bands),('annual',annual),('calibration',cal),('argmax',simple),('disjoint',disjoint)]:save(data,f)
df=pd.DataFrame(baskets);df.to_csv('priv9/baskets.csv',index=False,float_format='%.10g')
out=[]
for (m,g),b in df.groupby(['area','scope']):
    base=b[b.model=='Freq'].set_index('basket')
    for k,t in b.groupby('model'):
        a=t.set_index('basket');ok=(a.BA>1/3)&(a.Brier<base.Brier)&(a.negR>1/3)&(a.posR>1/3)&(a.negP>a.negPrev)&(a.posP>a.posPrev)
        ctrl=[b[b.model==z].set_index('basket') for z in ['D','U','Init','P']]
        compare=(a.BA>ctrl[0].BA)&(a.BA>ctrl[1].BA)&(a.Brier<ctrl[0].Brier)&(a.Brier<ctrl[1].Brier)
        joint=ok&compare&(a.Brier<ctrl[2].Brier)&(a.Brier<ctrl[3].Brier)
        out.append(dict(area=m,scope=g,model=k,beatDU=compare.sum(),joint=joint.sum(),n=len(t),complete=a.BA.notna().sum(),medianBA=a.BA.median(),medianBrier=a.Brier.median(),betterBrier=(a.Brier<base.Brier).sum(),all6=ok.sum()))
save(out,'baskets')
print('OK')
