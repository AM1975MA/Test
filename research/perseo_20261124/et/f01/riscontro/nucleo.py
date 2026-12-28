"""Formule originali archivi W39/stima39.py e W40/{stima40,motore40}.py. Solo definizioni numeriche."""
import numpy as np,itertools
ctx=list(itertools.product([0,2],[0,1],[0,1]))
def fit(X,ok,trainable,ix,mo,Y):
    n=len(ix);k=X.shape[-1]
    hist=np.full((n,3,5),np.nan);log=[]
    pred=np.full((n,2,3),np.nan);choices=np.full((len(mo)-1,3),-1,np.int8)
    penalty=np.array([10.,100.,1000.])[:,None,None]*np.eye(k)
    for month,(st,en) in enumerate(zip(mo,mo[1:])):
        last=ix.searchsorted(st-13,side='right')
        train=trainable[:last]&np.isfinite(Y[:last]).all(-1)
        tr,tt=np.where(train);ntr=train.any(1).sum()
        if ntr<26:continue
        dates=np.flatnonzero(np.isfinite(hist[:last,0,0]))[-52:]
        assert ix[tr[-1]]+8<=st-5
        if len(dates)>=13:
            assert np.isfinite(hist[dates]).all() and (ix[dates]+13<=st).all()
            choice=hist[dates].mean(0).argmin(1)
        else:choice=np.ones(3,int)
        choices[month]=choice
        log.append([st,ix[tr[-1]]+8,ntr,len(dates),len(tr)])
        v,t=np.where(ok&(ix[:,None]>=st)&(ix[:,None]<en))
        if not len(v):continue
        W=(1./train.sum(1)[tr])[:,None]
        assert abs(W.sum()-ntr)<1.e-6
        A=X[tr,tt].transpose(1,0,2);y=Y[tr,tt].T
        mx=(A*W).sum(1)/ntr;my=(y*W.T).sum(1)/ntr
        dev=np.sqrt(((A-mx[:,None,:])**2*W).sum(1)/ntr)
        dev[dev<1.e-10]=1.
        Z=(A-mx[:,None,:])/dev[:,None,:];test=(X[v,t]-mx)/dev
        cov=Z.transpose(0,2,1)@(W*Z);rhs=Z.transpose(0,2,1)@(W*(y-my[:,None])[:,:,None])
        beta=np.linalg.solve(cov[:,None]+penalty,np.broadcast_to(rhs[:,None],(3,3,k,1)))[...,0]
        out=np.zeros((len(v),3,5))
        out[:,:,:3]=np.einsum('nsk,slk->nsl',test,beta)+my[None,:,None]
        out[:,:,3]=my
        pred[v,t]=out[:,np.arange(3),choice]
        # Le perdite sono filtrate per maturità all'inizio di ogni mese.
        seen=trainable[v,t]&np.isfinite(Y[v,t]).all(1)
        if seen.any():
            d=v[seen];err=(out[seen]-Y[v[seen],t[seen],:,None])**2
            start=np.r_[0,np.flatnonzero(np.diff(d))+1]
            hist[d[start]]=np.add.reduceat(err,start,axis=0)/np.diff(np.r_[start,len(d)])[:,None,None]
    return pred,choices,np.array(log).reshape(-1,5)

def calibra(raw,ix,mo,train,y):
    # Le tre colonne sono cassa, alternativa a 21 sedute, alternativa con forza a 63.
    adj=raw.copy();err=np.zeros_like(raw);age=np.zeros(len(ix),int);log=[]
    valid=train&np.isfinite(raw).all(-1)&np.isfinite(y).all(-1)
    for start,en in zip(mo,mo[1:]):
        z=(ix>=start)&(ix<en)
        last=ix.searchsorted(start-13,side='right')
        dates=np.flatnonzero(valid[:last].any(1))[-52:]
        n=len(dates);age[z]=n
        if n<13:continue
        assert ix[dates[-1]]+8<=start-5
        a,c=np.where(valid[dates]);w=1./valid[dates].sum(1)[a,None]/n
        assert abs(w.sum()-1)<1.e-10
        x=raw[dates[a],c];r=y[dates[a],c]
        mx=(x*w).sum(0);mr=(r*w).sum(0)
        var=((x-mx)**2*w).sum(0);cov=((x-mx)*(r-mr)*w).sum(0);mse=((x-r)**2*w).sum(0)
        b=np.clip(cov/np.maximum(var+mse/n,1.e-16),0,1)
        alpha=(mr-b*mx)*n/(n+26)
        adj[z]=alpha+raw[z]*b;err[z]=mse**.5
        log.append([start,ix[dates[-1]]+8,n,*b,*alpha,*mse**.5])
    return adj,err,age,np.asarray(log).reshape(-1,12)
def Xdata(x,z,weights):
    X=np.zeros((*x.shape[:2],3,18));X[:,:,:,:11]=x[:,:,None,:];X[:,:,1:,11:]=z[:,None,:,:]
    X[...,0]=weights[:,:,None]
    return X
def stima(X,ok,train,ix,mo,y):
    r,b,l=fit(X,ok,train,ix,mo,y)
    adj,err,age,log=calibra(r,ix,mo,train,y)
    return r,adj,err,age,b,l,log
def verificata(X,ok,train,ix,mo,y):
    allr=stima(X,ok,train,ix,mo,y)
    cut=mo[48];n=sum(ix<cut)
    part=y[:n].copy();part[ix[:n]+8>=cut]=np.nan
    small=stima(X[:n],ok[:n],train[:n],ix[:n],mo[:49],part)
    for j,(aa,bb) in enumerate(zip(allr,small)):
        np.testing.assert_equal(aa[:n] if j<4 else (aa[:48] if j==4 else aa[aa[:,0]<cut]),bb)
    return allr

config=[(*c,0,0,5,-1) for c in ctx]+[(*c,a,q,h,k) for c in ctx for a in range(2) for q in range(2) for h in (5,20,0) for k in range(4)]
config.append((2,0,0,0,0,5,4))
cfg=np.array(config);cid=np.array([ctx.index(x[:3]) for x in config]);keys='bsraqhk'
def locate(b=2,s=0,r=0,a=0,q=1,h=0,k=1):
    return config.index((b,s,r,a,q,h,k)) if k!=-1 else ctx.index((b,s,r))
def indices(**kw):
    d=np.ones(len(config),bool)
    for k,v in kw.items():d&=np.isin(cfg[:,keys.index(k)],v)
    return np.flatnonzero(d)
fixed={'BP':locate(b=0,k=-1),'RELATIVA':locate(k=-1),'SOLO_E':locate(q=0,h=5,k=0),'NUOVI':locate(q=0,h=5,k=4),
       'QUALITA':locate(),'GREZZA':locate(q=0),'FISSA5':locate(h=5),'FISSA20':locate(h=20),'SENZA_L':locate(k=0),
       'PRUDENTE':locate(k=2),'SOLO_L':locate(k=3),'RANGO':locate(a=1),'BASE_BP':locate(b=0),'STRETTO':locate(s=1),'RIENTRO':locate(r=1),
       'CORRETTA_E5':locate(h=5,k=0),'GREZZA_E20':locate(q=0,h=20,k=0),'GREZZA_ERM':locate(q=0,k=0)}
ques={'attiva':({'k':-1},{'k':1}),'calibra':({'k':1,'q':0},{'q':1}),'soglia20':({'k':1,'h':5},{'h':20}),
      'errore':({'k':1,'h':5},{'h':0}),'errore20':({'k':1,'h':20},{'h':0}),
      'attesa':({'k':0},{'k':1}),'prudenza':({'k':1},{'k':2}),'ingresso':({'k':3},{'k':1}),
      'rango':({'k':1,'a':0},{'a':1}),'esposizione':({'k':1,'b':0},{'b':2}),'stop':({'k':1,'s':0},{'s':1}),'rientro':({'k':1,'r':0},{'r':1}),
      'soloE':({'k':-1},{'k':0}),'soloL':({'k':-1},{'k':3})}
confronti={'attiva':('QUALITA','RELATIVA'),'calibra':('QUALITA','GREZZA'),'soglia20':('FISSA20','FISSA5'),
 'errore':('QUALITA','FISSA5'),'errore20':('QUALITA','FISSA20'),'attesa':('QUALITA','SENZA_L'),'prudenza':('PRUDENTE','QUALITA'),
 'ingresso':('QUALITA','SOLO_L'),'rango':('RANGO','QUALITA'),'esposizione':('QUALITA','BASE_BP'),
 'stop':('STRETTO','QUALITA'),'rientro':('RIENTRO','QUALITA'),'soloE':('SENZA_L','RELATIVA'),'soloL':('SOLO_L','RELATIVA')}
def make_masks():
    spec={'LIBERA':np.arange(len(config)-1)}
    transfers={}
    for k,(cond,change) in ques.items():
        spec[k+'_0']=indices(**cond);spec[k+'_1']=indices(**{**cond,**change})
        im=np.full(len(config),-1)
        for ii in spec[k+'_0']:
            prm=dict(zip(keys,cfg[ii]))
            if prm['k']==-1:prm.update(q=1,h=0)
            im[ii]=locate(**{**prm,**change})
            assert im[ii] in spec[k+'_1']
        transfers[k+'_T']=im
    return spec,transfers
arms,trans=make_masks();adaptive=list(arms)+list(trans)
def scelta(v,a,q,h,k):
    n=v.shape[1];op=np.zeros((n,4),np.uint8)
    if k==-1:return op
    L=v[q,:,:,0];E=v[q,:,:,1+a]
    H=np.maximum(5.,v[2,:,:,1+a]*.10) if not h else h
    if k==4:
        att=L>=E;value=np.maximum(L,E)-H
    else:
        wait=np.minimum(L,L-E)+(H if k==2 else -H)
        att=(wait>=0 if k==2 else wait>0) if k!=0 else np.zeros_like(L,bool)
        value=np.where(att,np.maximum(wait,1.e-12),-np.inf if k==3 else E-H)
    good=np.isfinite(E)&np.isfinite(L)&(value>0)
    value=np.where(good,value,-np.inf)
    code=np.where(good,np.where(att,4,2)+np.array([0,4]),0)
    op[:,0]=np.where(value[:,0]>=value[:,1],code[:,0],code[:,1])
    op[:,1]=code[:,1];op[:,2]=code[:,0]
    return op
def options(fore):return np.stack([scelta(fore[cid[i]],*c[3:]) for i,c in enumerate(config)])
