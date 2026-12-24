from daily import *
from sklearn.metrics import recall_score,roc_auc_score,precision_score,confusion_matrix, f1_score
check('data','locked','paths')
summary=pd.read_csv('p9/summary.csv')
def auc(y,p):
    return roc_auc_score(y,p) if len(np.unique(y))==2 else np.nan
rows=[];details=[];private=[];perdates=[];coverage=[];support=[]
for m in areas:
    a=load('priv9/'+m+'_locked.npz');q=load('priv9/'+m+'.npz');r=load('priv2/'+m+'.npz')
    month=a['month'];names=list(a['names']);prob=a['p'];ixid=a['ids']
    y0=np.load('priv3/y'+m+'.npy');valid=np.isfinite(y0)
    y=np.select([y0<=-.03,y0>=.03],[0,2],default=1)
    actual=q['y'][q['cut'][21:][month],ixid]
    np.testing.assert_array_equal(actual,np.where(valid,y,-1))
    assert np.array_equal(ixid,r['X'][:,1])
    assert len(set(zip(month,ixid)))==len(month)
    for k in ['G','D','U','P','Init','S147','S347']:
        ss=[147,347] if k not in ['S147','S347'] else [int(k[1:])]
        raw=np.mean([load('priv9/'+m+'_'+(k if k in ['D','U','P'] else 'G')+str(s)+'.npz')['zero' if k=='Init' else 'p'].astype(float) for s in ss],0)
        t=np.repeat(np.arange(10,55),np.diff(q['ptr'])[10:])
        yy=np.concatenate([q['y'][d,q['ids'][q['ptr'][j]:q['ptr'][j+1]]] for j,d in enumerate(q['cut']) if j>=10])
        fr=[]
        Y=q['y']
        for d in q['cut']:
            c=np.array([(Y[:d-19]==l).sum(1) for l in range(3)]).T
            use=c.sum(1)>0;c=c[use]
            fr.append((1+(c/c.sum(1,keepdims=True)).sum(0))/(3+len(c)))
        fr=np.asarray(fr)
        choice=pd.read_csv('p9/choices_'+m+'.csv');choice=choice[choice.model==k].set_index('origin')
        for j in range(21,55):
            d=q['cut'][j];va=(q['cut'][t]<=d-20)&(yy>=0)
            v=t[va];w=1/np.bincount(v)[v];w/=w.sum();p=raw[va];u=yy[va]
            losses={}
            for temp in (1.,.75,1.5):
                z=p**(1/temp);z/=z.sum(1,keepdims=True)
                losses[temp]=-w@np.log(z[np.arange(len(z)),u].clip(1e-12))
            T=min(losses,key=losses.get)
            assert T==choice.loc[j,'T']
            z=p**(1/T)
            bas=[]
            for alpha in (0.,.5,1.):
                h=(z/fr[v]**alpha).argmax(1)
                C=np.bincount(3*u+h,weights=w,minlength=9).reshape(3,3)
                bas.append((np.diag(C)/C.sum(1)).mean())
            assert abs(max(bas)-bas[int(2*choice.loc[j,'alpha'])])<1e-9
            assert np.max(q['cut'][v])+19<d
            p=raw[t==j]**(1/T);p/=p.sum(1,keepdims=True)
            np.testing.assert_allclose(p,prob[month==j-21,names.index(k)],atol=2e-10)
            pred=(p/fr[j]**choice.loc[j,'alpha']).argmax(1)
            np.testing.assert_array_equal(pred,a['label'][month==j-21,names.index(k)])
    for g in ['cat','A2_dec']:
        ix=np.flatnonzero(valid&((r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0))
        yy=y[ix];t=month[ix];w=1/np.bincount(t)[t];w/=w.sum();ev=yy!=1;Z=np.eye(3)[yy]
        for j,k in enumerate(names):
            p=prob[ix,j];pred=a['label'][ix,j]
            rec=recall_score(yy,pred,average=None,sample_weight=w)
            prec=precision_score(yy,pred,average=None,sample_weight=w,zero_division=np.nan)
            b=w@((p-Z)**2).sum(1);f=f1_score(yy,pred,average='macro',sample_weight=w)
            record=dict(BA=rec.mean(),F1=f,negR=rec[0],posR=rec[2],negP=prec[0],posP=prec[2],Brier=b)
            base=summary[(summary.area==m)&(summary.scope==g)&(summary.model==k)].iloc[0]
            for key,val in record.items():np.testing.assert_allclose(base[key],val,atol=1e-8,rtol=0,equal_nan=True)
            vals=[]
            for d in range(34):
                take=t==d;ee=take&ev;h=confusion_matrix(yy[take],pred[take],labels=[0,1,2])
                aa=auc(ev[take],1-p[take,1]);bb=auc(yy[ee]==2,p[ee,2]/(p[ee,0]+p[ee,2]))
                vals.append([aa,bb])
                perdates.append(dict(area=m,scope=g,model=k,date=r['dates'][d],n=sum(take),event=aa,direction=bb,
                    brier=((p[take]-Z[take])**2).sum(1).mean(),**dict(zip(['nn','nc','np','cn','cc','cp','pn','pc','pp'],h.ravel()))))
            val=np.array(vals);x=np.nanmean(val,axis=0)
            rows.append(dict(area=m,scope=g,model=k,n=len(ix),**record,eventAUC=x[0],signAUC=x[1],eventMonths=sum(np.isfinite(val[:,0])),signMonths=sum(np.isfinite(val[:,1]))))
    ids=np.unique(ixid);end=q['cut'][-1]-19;train=(Y[:end]>=0).sum(0)
    out=[]
    for i in ids:
        mask=ixid==i;v=mask&valid;dn=v&(y==0);up=v&(y==2)
        rec=dict(area=m,ticker=r['names'][i],train_finale=train[i],previsioni=mask.sum(),esiti=v.sum(),ribassi=dn.sum(),rialzi=up.sum())
        for k in ['G','D','U']:
            h=a['label'][:,names.index(k)]
            rec.update({k+'_ribassi_colti':(dn&(h==0)).sum(),k+'_rialzi_colti':(up&(h==2)).sum(),
              k+'_segno_opposto':((dn&(h==2))|(up&(h==0))).sum(),k+'_estremi_non_segnalati':((dn|up)&(h==1)).sum(),
              k+'_falsi_allarmi':(v&(y==1)&(h!=1)).sum()})
        out.append(rec)
    df=pd.DataFrame(out)
    assert (df.G_ribassi_colti+df.G_rialzi_colti+df.G_segno_opposto+df.G_estremi_non_segnalati==df.ribassi+df.rialzi).all()
    private.extend(out)
    coverage.append(dict(area=m,tickers=len(ids),evaluated=sum(df.esiti>0),rows=len(ixid),valid=sum(valid),train_final=sum(train),median_fit=df.train_finale.median(),without_history=sum(df.train_finale==0),median_down=df.ribassi.median(),median_up=df.rialzi.median(),both5=sum((df.ribassi>=5)&(df.rialzi>=5))))
save(rows,'audit');save(coverage,'coverage')
for m in areas:save([d for d in perdates if d['area']==m],'months_'+m)
pd.DataFrame(private).to_csv('Perseo_L04P9_ticker.csv',sep=';',index=False,encoding='utf-8-sig')
print('OK 714 choices, 54 scores, all ticker counts')
