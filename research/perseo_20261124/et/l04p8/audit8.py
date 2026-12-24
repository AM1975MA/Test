from data8 import *
from sklearn.metrics import recall_score,roc_auc_score,precision_score,confusion_matrix, f1_score
check('data','locked','paths','extended')
def auc(y,p,t):
    w=1/np.bincount(t)[t]
    vals=[roc_auc_score(y[t==d],p[t==d]) for d in np.unique(t) if len(np.unique(y[t==d]))==2]
    return roc_auc_score(y,p,sample_weight=w),np.mean(vals),len(vals)
rows=[];details=[];curve=[];perdates=[]
main=pd.read_csv('p8/summary.csv')
for m in areas:
    a=load('priv8/'+m+'_locked.npz');q=load('priv8/'+m+'.npz');r=load('priv2/'+m+'.npz')
    month=a['month'];names=list(a['names'])+['G_ext'];ext=load('priv8/'+m+'_ext.npz')
    prob=np.concatenate([a['p'],ext['p'][:,None]],axis=1)
    y0=np.load('priv3/y'+m+'.npy');valid=np.isfinite(y0)
    y=np.select([y0<=-.03,y0>=.03],[0,2],default=1)
    np.testing.assert_array_equal(q['y'][q['ptr'][21]:][valid],y[valid])
    np.testing.assert_array_equal(valid,q['y'][q['ptr'][21]:]>=0)
    for g in ['cat','A2_dec']:
        ix=np.flatnonzero(valid&((r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0))
        yy=y[ix];t=month[ix];w=1/np.bincount(t)[t];w/=w.sum();ev=yy!=1;Z=np.eye(3)[yy]
        for j,k in enumerate(names):
            p=prob[ix,j];pred=(p/prob[ix,0]).argmax(1) if j else p.argmax(1)
            rec=recall_score(yy,pred,average=None,sample_weight=w)
            prec=precision_score(yy,pred,average=None,sample_weight=w,zero_division=np.nan)
            b=w@((p-Z)**2).sum(1);f=f1_score(yy,pred,average='macro',sample_weight=w)
            h=confusion_matrix(yy,pred)
            record=dict(BA=rec.mean(),F1=f,negR=rec[0],posR=rec[2],negP=prec[0],posP=prec[2],Brier=b)
            if k!='G_ext':
                base=main[(main.area==m)&(main.scope==g)&(main.model==k)].iloc[0]
                for key,val in record.items():np.testing.assert_allclose(base[key],val,atol=1e-8,rtol=0,equal_nan=True)
                np.testing.assert_array_equal(pred,a['label'][ix,j])
            evauc,evmo,ne=auc(ev,1-p[:,1],t)
            posauc,posmo,ns=auc(yy[ev]==2,p[ev,2]/(p[ev,0]+p[ev,2]),t[ev])
            rows.append(dict(area=m,scope=g,model=k,n=len(ix),**record,eventAUC=evauc,eventWithin=evmo,monthsEvent=ne,
               signAUC=posauc,signWithin=posmo,monthsSign=ns))
            if k=='G_ext':details.append(dict(area=m,scope=g,**dict(zip(['nn','nc','np','cn','cc','cp','pn','pc','pp'],h.ravel()))))
            if k in ['G','R','GD','D','G_ext']:
                for d in range(34):
                    take=t==d;ee=take&ev;h=confusion_matrix(yy[take],pred[take],labels=[0,1,2])
                    def A(z,x):return roc_auc_score(z,x) if len(np.unique(z))==2 else np.nan
                    perdates.append(dict(area=m,scope=g,model=k,date=r['dates'][d],n=sum(take),
                         event=A(ev[take],1-p[take,1]),direction=A(yy[ee]==2,p[ee,2]/(p[ee,0]+p[ee,2])),
                         **dict(zip(['nn','nc','np','cn','cc','cp','pn','pc','pp'],h.ravel()))))
        tr=pd.read_csv('p8/extended_traces.csv').query("area==@m")
        for i,(ep,z) in enumerate(tr.groupby('epoch')):
            p=ext['paths'][ix,i];pred=(p/prob[ix,0]).argmax(1)
            rec=recall_score(yy,pred,average=None,sample_weight=w)
            curve.append(dict(area=m,scope=g,epoch=ep,train=z.train.mean(),val=z.val.mean(),chosen=z.selected.sum(),outerLL=-w@np.log(p[np.arange(len(ix)),yy].clip(1e-12)),BA=rec.mean(),negR=rec[0],posR=rec[2],Brier=w@((p-Z)**2).sum(1)))
save(rows,'audit');save(details,'extended_confusion');save(curve,'curve');save(perdates,'months')
print('60 metric sets checked. OK')
