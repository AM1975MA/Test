"""Paired raw probability diagnostics with identical weights across trading dates."""
from daily import *
check('locked','paths')
rows=[];details=[];fine=[]
for m in areas:
    a=load('priv9/'+m+'_locked.npz');q=load('priv9/'+m+'.npz');r=load('priv2/'+m+'.npz')
    month=a['month'];names=list(a['names']);prob=a['p'];ixid=a['ids']
    y=q['y'][q['cut'][21:][month],ixid]
    tr=pd.read_csv('p9/train_'+m+'.csv');s=pd.read_csv('p9/choices_'+m+'.csv')
    for k in ['G','D','P','U']:
        for seed in [147,347]:
            b=tr[(tr.model==k)&(tr.seed==seed)]
            d=s[s.model==k]
            rows.append(dict(area=m,model=k,seed=seed,epochs=len(b),updates=b.steps.iloc[-1],epochs_to_first_external=sum(b.origin<=21),
                avg_days=b.days.mean(),epoch1=b.trainLL.iloc[0],epoch8=b.trainLL.iloc[7],last=b.trainLL.iloc[-1],innerLL=d.innerLL.mean(),
                T075=sum(d['T']==.75),T1=sum(d['T']==1),T15=sum(d['T']==1.5),alpha0=sum(d.alpha==0),alpha05=sum(d.alpha==.5),alpha1=sum(d.alpha==1)))
    start=q['ptr'][21]-q['ptr'][10]
    for g in ['cat','A2_dec']:
        ix=np.flatnonzero((y>=0)&((r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0))
        yy=y[ix];t=month[ix];w=1/np.bincount(t)[t];w/=w.sum();Z=np.eye(3)[yy]
        raw={}
        for k in ['G','D','P','U']:
            z=[load('priv9/'+m+'_'+k+str(s)+'.npz') for s in [147,347]]
            raw[k]=.5*(z[0]['p'][start:][ix].astype(float)+z[1]['p'][start:][ix])
            if k=='G':
                raw['Init']=.5*(z[0]['zero'][start:][ix].astype(float)+z[1]['zero'][start:][ix])
                raw['147']=z[0]['p'][start:][ix].astype(float);raw['347']=z[1]['p'][start:][ix].astype(float)
        for k,p in raw.items():
            b=((p-Z)**2).sum(1);ll=-np.log(p[np.arange(len(ix)),yy].clip(1e-12))
            cur=((raw['G']-Z)**2).sum(1)
            diff=np.bincount(t,weights=cur-b)/np.bincount(t)
            details.append(dict(area=m,scope=g,model=k,n=len(t),Brier=w@b,LL=w@ll,prob_move=(.5*w@np.abs(p-raw['Init']).sum(1)),
              datesGbetter=sum(diff<0),datesGworse=sum(diff>0)))
        main=prob[ix,1];label=a['label'][ix,1]
        for c in range(3):
            fine.append(dict(area=m,scope=g,cls=c,observed=w@Z[:,c],predicted=w@main[:,c],called=w@(label==c),
                mean_prob_true=w[yy==c]@main[yy==c,c]/w[yy==c].sum()))
save(rows,'learning');save(details,'raw');save(fine,'rates')
