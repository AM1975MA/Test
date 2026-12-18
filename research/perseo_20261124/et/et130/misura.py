"""Matched external-period scores and fixed decision crossovers."""
import numpy as np
import pandas as pd
from __main__ import M, O, T, key, rd, save, label, losses, data, pair_acc

def evaluate(tape):
    months=[];details=[];cross=[];bench=[];attempts=[]
    local=rd('et122/out/local.csv').query("scope=='all'").set_index(key)
    for m in M:
        d=data(m)
        for mm,dt,t,g,z,v,p,ix in tape:
            if mm!=m:continue
            base=dict(market=m,month=dt[:7])
            okdate=t.complete.all()
            if okdate:
                y=label(t,d)[t.ok]
            else:y=np.full(len(g),np.nan)
            ok=np.isfinite(y)
            up=y>=.05;dn=y<=-.05;ext=up|dn;rep=g.rep.to_numpy()
            l=losses(g,y,z,v)
            def vals(c,simple):
                return np.array([next(iter(l[c].values())),l[c][ix[c]],l[c][simple] if isinstance(simple,str) else simple])
            def emit(c,n,arr):
                assert n>0 and np.isfinite(arr).all()
                if dt>=T:months.append(dict(layer=c,**base,n=n,ref=arr[0],new=arr[1],simple=arr[2]))
            def more(tag,n,arr):
                if n>0 and dt>=T:details.append(dict(item=tag,**base,n=n,ref=arr[0],new=arr[1],simple=arr[2]))
            def interaction(tag,x,changed):
                if dt>=T:
                    cross.append(dict(task=tag,**base,base=x[0],new=x[1],adapt=x[2],both=x[3],
                                      effect=x[1]-x[0],adapt_effect=x[3]-x[2],interaction=x[3]-x[2]-x[1]+x[0],
                                      changed=changed[0],changed_adapt=changed[1]))
            for obj,models in l.items():
                for model,loss in models.items():
                    attempts.append(dict(layer=obj,**base,model=model,loss=loss,chosen=model==ix[obj]))
            if 'L09' in l:
                emit('L09',1,vals('L09','zero'))
                assert v.weight>0 and abs(v.ET105_net-(v.weight*v.ET105-v.cost4))<1e-10
                x=[z['L09'][j]*v.weight>threshold for threshold in (0.,v.cost4) for j in ('ET99',ix['L09'])]
                b=10000*(v.spread*v.weight-v.cost4)
                interaction('saldo_pb',b*np.array(x),[int(x[0]!=x[1]),int(x[2]!=x[3])])
                more('cambi_soglia_zero',1,[int(x[0]),int(x[1]),0])
                more('cambi_soglia_costo',1,[int(x[2]),int(x[3]),0])
            if not okdate:continue
            assert ok.sum()>0
            c=local.loc[m,dt]
            assert c.n==ok.sum() and c.ext==ext.sum()
            a=vals('L03',np.mean((p.prior-ext[ok])**2))
            emit('L03',ok.sum(),a)
            b=vals('L06','fixed')
            emit('L06',ok.sum(),b)
            saved={'amp':a[0],'prior':a[2],'is1':b[0]/100,'is0':b[2]/100}
            ci=[z['L06'][k][:,ok] for k in ['scale',ix['L06'],'fixed']]
            more('coverage',ok.sum(),[100*np.mean((y[ok]>=lo)&(y[ok]<=hi)) for lo,hi in ci])
            more('width',ok.sum(),[100*np.mean(hi-lo) for lo,hi in ci])
            if 'L04' in l:
                b=vals('L04','neutral')
                emit('L04',ext.sum(),b)
                saved.update(bN=b[0],bO=l['L04']['O'])
                pairs,acc=pair_acc(g,[z['L04'][k] for k in ('N',ix['L04'],'neutral')])
                more('pair_auc',pairs,acc)
                more('brier_O',ext.sum(),[l['L04']['O'],b[1],b[2]])
            total=np.zeros(3)
            for i,mask in enumerate([up,dn,ok&~ext]):
                name='L05'+str(i)
                if mask.any():
                    arr=vals(name,'fixed')
                    more(name,mask.sum(),arr)
                    total+=arr*mask.sum()
                    saved.update({kind+str(i):arr[j]/10000 for kind,j in [('scale',0),('fixed',2)]})
            emit('L05',ok.sum(),total/ok.sum())
            for col,val in saved.items():assert abs(val-c[col])<1e-10,(m,dt,col,val,c[col])
            bench.append(dict(**base,n=ok.sum(),checks=len(saved),error=max(abs(val-c[k]) for k,val in saved.items())))
            x=[np.square(a[ok]*b[ok]-up[ok]).mean() for b in [g.N.to_numpy(),z['L04'][ix['L04']]] for a in [g.A.to_numpy(),z['L03'][ix['L03']]]]
            counter=int((abs(g.A.to_numpy()[ok]-z['L03'][ix['L03']][ok])>1e-12).sum())
            interaction('brier_up',x,[counter,counter])
            if 'L07' in l:
                emit('L07',(rep&ok).sum(),-vals('L07','vol'))
                more('auc_orig',(rep&ok).sum(),-vals('L07','ORIG'))
            if 'L08' in l:
                emit('L08',10,-vals('L08','vol'))
                names=['ET90',ix['L08'],'vol']
                pools=[z['L08'][k] for k in names]
                more('down10',10,[100*dn[rep][u].mean() for u in pools])
                nwin=up[rep].sum()
                if nwin:more('recall',nwin,[100*up[rep][u].sum()/nwin for u in pools])
                more('replaced10',10,[0,10-len(set(pools[0])&set(pools[1])),10-len(set(pools[0])&set(pools[2]))])
                pos=g.position.to_numpy()[rep]
                sub=[u[np.lexsort((pos[u],-s[u]))[:2]] for s in [-pos,g.N.to_numpy()[rep]] for u in pools[:2]]
                change=[2-len(set(sub[j])&set(sub[j+1])) for j in [0,2]]
                interaction('saldo2_pp',[50*(int(up[rep][i].sum())-int(dn[rep][i].sum())) for i in sub],change)
    assert sum(r['n'] for r in bench)==local.n.sum()
    a=pd.DataFrame(months)
    assert not a.duplicated(['layer','market','month']).any()
    assert a.groupby('layer').market.nunique().eq(3).all()
    save(a,O/'modelli.csv')
    save(details,O/'diagnosi.csv')
    save(cross,O/'incroci.csv')
    save(bench,O/'parita.csv')
    tr=pd.DataFrame(attempts)
    tr['period']=np.where(tr.month<T,'sviluppo','verifica')
    save(tr.groupby(['layer','market','period','model'],as_index=False).agg(months=('loss','size'),mean_loss=('loss','mean'),selected=('chosen','sum')),O/'varianti.csv')
    print(a.groupby(['layer','market']).agg({'n':['size','sum'],'ref':'mean','new':'mean','simple':'mean'}))
