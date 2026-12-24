"""Nested prequential selection. No read of any outer scoring file."""
from net import *
main=['Net','Ridge','RF','XGB','Cat']
def threshold(p,y):
    # Protect even reversals outside future A2 and irrespective of S.
    return max(a for a in [0,.10,.15,.20,.25] if not np.any((p<a)&(y>0)))
def stop(loss):
    best=0
    for e in range(1,len(loss)):
        if loss[e]<loss[best]-.0001:best=e
        if e-best>=4:break
    return best,e
def run(m):
    q=Walk(m);N=len(q.j)
    net={k:dict(np.load('priv7/'+m+'_'+k+'.npz')) for k in specs}
    other=dict(np.load('priv7/classic_'+m+'.npz'));names=other['names']
    families=main+['Freq']+list(specs)
    prob=np.full((N,len(families)),np.nan);log=[];curves=[];tracks=[];history=[];audit=[]
    limit=np.zeros((34,len(families)))
    for j in range(10,55):
        tr,te,x,b,y,w=q.advance(j)
        dates=np.unique(q.j[tr]);freq=(w@y*len(dates)+1)/(len(dates)+2)
        prob[te,5]=freq
        audit.append(dict(m=m,date=q.dates[j],j=j,cut=q.cut[j],train_end=q.cut[q.j[tr].max()]+19,dates=len(dates),rows=len(tr),eligible=len(te)))
        if j<21:continue
        va=tr[q.j[tr]>=10];ty=q.j[va];unique=np.unique(ty);Y=q.y[va]
        assert len(unique)>=3 and q.cut[ty.max()]+19<q.cut[j] and len(np.unique(y))==2
        W=1/np.bincount(ty)[ty]/len(unique)
        assert np.isclose(W.sum(),1)
        ref=W@((prob[va,5]-Y)**2)
        base=dict(m=m,date=q.dates[j],j=j,cut=q.cut[j],train_end=q.cut[ty.max()]+19,n_inner=len(unique),n_val=len(va),n_fit=len(tr),eligible=len(te))
        cand={};byname={}
        for name,obj in net.items():
            nparam=sum((i+1)*o for i,o in shape(name))
            for h,lr in enumerate(lrs):
                z=obj['pred'][va,h];v=W@((z-Y[:,None])**2)
                train=obj['log'][unique,h].mean(0);assert np.isfinite(train).all()
                k,end=stop(v)
                curves.append(dict(m=m,date=q.dates[j],arch=name,params=nparam,lr=lr,best=k+1,stop=end+1,train0=train[0],train=train[k+1],train24=train[24],val1=v[0],val=v[k],val24=v[23],freq=ref))
                for ep in range(24):tracks.append((m,q.dates[j],name,lr,ep+1,train[ep+1],v[ep],int(ep==k),int(ep<=end)))
                cand[(name,h)]=dict(name=name,params=nparam,lr=lr,ep=k+1,Brier=v[k],full=obj['pred'][:,h,k],seedgap=W@obj['variation'][va,h,k])
        def pick(choices,tol):
            low=min(o['Brier'] for o in choices)
            return min((o for o in choices if o['Brier']<=low+tol),key=lambda o:(o['params'],o['ep'],o['lr'],o['Brier']))
        byname['Net']=pick([o for o in cand.values() if o['name'] not in ('Own','Mean')],.001)
        for k in specs:byname[k]=pick([o for o in cand.values() if o['name']==k],.001)
        for k in main[1:]:
            cols=[i for i,n in enumerate(names) if n.startswith(k+'_')]
            err=W@((other['pred'][va][:,cols]-Y[:,None])**2);h=cols[np.argmin(err)]
            byname[k]=dict(name=str(names[h]),Brier=err.min(),full=other['pred'][:,h])
            for ci,v in zip(cols,err):history.append(dict(m=m,date=q.dates[j],config=names[ci],brier=v,chosen=int(h==ci)))
        byname['Freq']=dict(name='Freq',Brier=ref,full=prob[:,5])
        for h,k in enumerate(families):
            c=byname[k];p=c['full'];a=threshold(p[va],Y)
            assert np.isfinite(p[va]).all() and np.isfinite(p[te]).all()
            prob[te,h]=p[te];limit[j-21,h]=a
            log.append(dict(**base,model=k,choice=c['name'],params=c.get('params',0),lr=c.get('lr',0),epochs=c.get('ep',0),val=c['Brier'],freq=ref,threshold=a,below=sum(p[va]<a),seedgap=c.get('seedgap',np.nan)))
    r=dict(np.load('priv4/'+m+'.npz'));prev=r['prev'];S=r['calls'][:,0];D=dict(np.load('privD/'+m+'.npz'))
    pm=D['calls'][:,list(D['labels']).index('PM')];assert np.array_equal(S,D['calls'][:,0])
    z=q.j>=21;ix=q.row[z];months=q.j[z]-21;old=q.s[z]
    assert np.array_equal(r['keys'][ix,0],q.i[z]) and np.array_equal(r['keys'][ix,1],months)
    allow=(prev[ix]>=0)&(S[prev[ix]]==old)&(S[ix]!=old)
    assert (r['day'][prev[ix[allow]]]+19<r['day'][ix[allow]]).all()
    full=np.full((len(S),len(families)),np.nan);full[ix]=prob[z]
    ss=np.zeros(len(S),int);ss[ix]=old;gate=np.zeros(len(S),bool);gate[ix]=allow
    calls=[S,pm];labels=['S','PM']
    for mode in ('','20'):
        for h,k in enumerate(families[:6]):
            action=allow&(prob[z,h]<(limit[months,h] if not mode else .20))
            change=S.copy();change[ix[action]]=old[action]
            calls.append(change);labels.append(k+mode)
    out=np.column_stack(calls);assert np.isfinite(prob[z]).all() and (abs(out)==1).all()
    np.savez_compressed('priv7/out_'+m+'.npz',calls=out,labels=labels,prob=full,models=families,limit=limit,s=ss,regular=D['regular'],gate=gate)
    save(audit,'p7/folds_'+m);save(history,'p7/tuning_'+m)
    save([v for v in log if v['model'] in families[:6]],'p7/choices_'+m)
    save(log,'priv7/choices_'+m);save(curves,'priv7/curves_'+m)
    save(pd.DataFrame(tracks,columns='m date name lr epoch train validation best monitored'.split()),'priv7/tracks_'+m)
    print(m,len(ix),sum(allow),min(t['n_inner'] for t in log),max(t['n_inner'] for t in log))
if __name__=='__main__':
    check('input','data','paths','tree')
    for m in areas:run(m)
