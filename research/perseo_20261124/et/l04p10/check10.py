from select10 import *
from sklearn.metrics import roc_auc_score,recall_score
from scipy.special import expit,logit
subprocess.run(['sha256sum','-c','--quiet','p10/locked.sha256','p10/input.sha256','p10/paths.sha256'],check=True)
d=pd.read_csv('Perseo_L04P10_ticker.csv',sep=';',decimal=',')
out=pd.read_csv('p10/summary.csv');c9=pd.read_csv('p9/summary.csv');a9=pd.read_csv('p9/audit.csv')
conf=pd.read_csv('p10/confusion.csv')
total=0;learn=[]
for m in areas:
    q=load('priv9/'+m+'.npz');a=load('priv10/'+m+'_locked.npz');old=load('priv9/'+m+'_locked.npz')
    r=load('priv2/'+m+'.npz');Y=q['y'];cut=q['cut']
    month=a['month'];ids=a['ids'];y=Y[cut[month+21],ids]
    assert len(set(zip(month,ids)))==len(y)
    ret=np.load('priv3/y'+m+'.npy')
    np.testing.assert_array_equal(y,np.select([~np.isfinite(ret),ret<=-.03,ret>=.03],[-1,0,2],default=1))
    np.testing.assert_array_equal(a['label'][:,5],old['label'][:,1])
    np.testing.assert_array_equal(a['p'][:,5],old['p'][:,1])
    np.testing.assert_array_equal(a['label'][:,6]==1,old['label'][:,1]==1)
    t=np.repeat(np.arange(10,55),np.diff(q['ptr'])[10:])
    yy=Y[cut[t],q['ids'][q['ptr'][10]:]]
    raw={}
    for k in 'ABP':
        for seed in [147,347]:
            z=load('priv10/'+m+'_'+k+str(seed)+'.npz')
            raw[k+str(seed)]=z['p'][:,1].astype(float);raw['I'+k+str(seed)]=z['zero'][:,1].astype(float)
            trace=z['trace']
            assert np.all(trace[:,4]+19<cut[trace[:,0].astype(int)])
            learn.append(dict(area=m,model=k,seed=seed,epochs=len(trace),updates=int(trace[-1,2]),first=trace[0,5],epoch8=trace[7,5],final=trace[-1,5]))
        for l in [k,'I'+k]:raw[l]=np.mean([raw[l+str(seed)] for seed in [147,347]],0)
    pairs=[('A','B'),('A','P'),('IA','IB'),('A147','B147'),('A347','B347')]
    choice=pd.read_csv('p10/choices_'+m+'.csv')
    freq=pd.read_csv('p9/choices_'+m+'.csv').query("model=='G'")[['neg','central','pos']].to_numpy()
    F=[]
    daily=np.array([(Y==i).sum(1) for i in range(3)]).T
    for end in cut:
        b=daily[:max(0,end-19)];b=b[b.sum(1)>0]
        F.append((1+(b/b.sum(1,keepdims=True)).sum(0))/(3+len(b)))
    F=np.array(F);np.testing.assert_allclose(F[21:],freq,atol=1e-9)
    for j in range(21,55):
        va=(cut[t]<=cut[j]-20)&(yy>=0);ev=va&(yy!=1)
        assert np.all(t[va]<j) and np.max(cut[t[va]])+19<cut[j]
        for i,(l,k) in enumerate(pairs):
            row=choice[(choice.origin==j)&(choice.model==a['names'][i])].iloc[0]
            vals=[]
            for key,mask,positive,expect in [(l,va,yy!=1,row.TA),(k,ev,yy==2,row.TB)]:
                x=logit(np.clip(raw[key],1e-12,1-1e-12))
                loss=[]
                for temp in (1.,.75,1.5):
                    cv=t[mask];ll=np.logaddexp(0,x[mask]/temp*np.where(positive[mask],-1,1))
                    loss.append(np.average(ll,weights=1/np.bincount(cv)[cv]))
                assert (1.,.75,1.5)[np.argmin(loss)]==expect
                vals.append(expit(x/expect))
            aa,bb=vals;pr=np.array([aa-aa*bb,1-aa,aa*bb]).T
            scores=[]
            for h in (0.,.5,1.):
                pred=np.argmax(pr[va]/F[t[va]]**h,1);u=yy[va]
                c=np.bincount(3*u+pred,weights=1/np.bincount(t[va])[t[va]],minlength=9).reshape(3,3)
                scores.append((np.diag(c)/c.sum(1)).mean())
            assert abs(max(scores)-scores[int(2*row.alpha)])<1e-10
            np.testing.assert_allclose(pr[t==j],a['p'][month==j-21,i],atol=1e-10)
            pred=(pr[t==j]/F[j]**row.alpha).argmax(1)
            np.testing.assert_array_equal(pred,a['label'][month==j-21,i])
            total+=1
    tick=d[d.area==m].set_index('ticker');assert len(tick)==len(set(ids)) and tick.esiti.sum()==(y>=0).sum()
    assert tick.previsioni.sum()==len(y)
    for g in ['cat','A2_dec']:
        v=(y>=0)&((r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0);e=v&(y!=1)
        for i,k in enumerate(a['names']):
            o=out[(out.area==m)&(out.scope==g)&(out.model==k)].iloc[0]
            p=a['p'][:,i];h=a['label'][:,i];s=p[:,2]/(1-p[:,1])
            we=1/np.bincount(month[e])[month[e]];w=1/np.bincount(month[v])[month[v]]
            auc=[]
            for j in range(34):
                use=e&(month==j)
                if len(set(y[use]))==2:auc.append(roc_auc_score(y[use]==2,s[use]))
            ev=y[v]!=1;call=h[v]!=1;hit=ev&(y[v]==h[v])
            br=np.average((s[e]-(y[e]==2))**2,weights=we)
            checks=dict(signAUC=np.mean(auc),signBrier=br,signedRecall=w@hit/(w@ev),
               signedPrecision=w@hit/(w@call) if w@call else np.nan,BA=recall_score(y[v],h[v],average='macro',sample_weight=w),
               Brier=np.average(((np.eye(3)[y[v]]-p[v])**2).sum(1),weights=w))
            for col,val in checks.items():np.testing.assert_allclose(o[col],val,atol=2e-8,rtol=0,equal_nan=True)
            if k=='P9':
                for df,cols in [(c9,['signedRecall','signedPrecision','BA','Brier','negR','posR','eventBrier']),(a9,['signAUC','eventAUC'])]:
                    row=df[(df.area==m)&(df.scope==g)&(df.model=='G')].iloc[0]
                    for col in cols:np.testing.assert_allclose(o[col],row[col],atol=1e-8)
            if g=='cat' and k in ('P9','P10','Fixed9'):
                z=conf[(conf.area==m)&(conf.scope==g)&(conf.model==k)].iloc[0]
                for col,val in [('ribassi_colti',z.nn),('rialzi_colti',z.pp),('opposti',z.np+z.pn),('persi',z.pc+z.nc),('falsi',z.cn+z.cp)]:
                    assert tick[k+'_'+col].sum()==val
                assert (tick[[k+'_'+col for col in ('ribassi_colti','rialzi_colti','opposti','persi')]].sum(axis=1)==tick.ribassi+tick.rialzi).all()
write(learn,'learning')
print('OK',total,'inner choices,',len(out),'metric rows,',len(d),'ticker rows, P9 exact comparator')
