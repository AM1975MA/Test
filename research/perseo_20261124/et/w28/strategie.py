"""W28 regole del piano. Le funzioni di scelta ricevono soltanto i prefissi."""
from base import *
def graduatoria(history,allowed):
    assert len(history)==127 and history.shape[1]==len(allowed)
    r=np.diff(history,axis=0)
    moves=history[-1]-history[-1-np.array([5,21,63,126])]
    keep=allowed & (np.isfinite(r).sum(0)>=100) & np.isfinite(moves).all(0)
    ids=np.flatnonzero(keep);assert len(ids)>=2
    a=moves[:,ids]
    sd=np.nanstd(r[-63:,ids],axis=0,ddof=1)
    strength=a[2]/np.maximum(sd,1e-8)
    f,m,q,h,u=rankdata(np.vstack([a,strength]),axis=1)/len(ids)
    scores=np.stack([.2*m+.4*q+.4*h,.4*q+.3*u-.3*f+.3,.4*(1-m)+.4*f+.2*h])
    assert np.isfinite(scores).all()
    return ids,scores,((a[1]>=0)|(a[2]>=0))
def ordine(info,peso):
    ids,sc,on=info
    s=peso@sc
    b=np.argsort(-s,kind='stable')[:2]
    return ids[b],on[b]*.5
def composizione(nav,days):
    if nav is None:return np.ones(3)/3
    assert nav.shape==(3,len(days)) and (nav[:,0]==10000).all()
    ann=np.log(nav[:,-1]/nav[:,0])*365.2425/(days[-1]-days[0]).days
    val=np.exp(np.clip(ann,-.5,.5)/.20)
    return 1/6+.5*val/val.sum()
def planL(n,cash):
    return (np.full((n,2),cash,dtype=int),np.zeros((n,2)),np.ones(n,'u1'),np.zeros(n,bool),np.ones(n),np.zeros(n,bool))
def libero(m,z,mo,keep):
    n=z.n;init=mo[27];st=mo[48];last=mo[80]
    l=C.raw[m][1];o=C.raw[m][3]
    lib={k:planL(n,z.cash) for k in 'MQTL'}
    features={};uni=np.zeros(z.cash,bool);rows=[]
    for i in range(26,82):
        h=mo[i]+1;end=mo[i+1]+1
        hist=l[o+h-127:o+h]
        info=graduatoria(hist,keep)
        if i>=48:uni[info[0]]=True
        if i in (27,48,60,72,81):
            # Ricalcolo con colonne fisicamente ristrette al paniere.
            small=graduatoria(hist[:,keep],np.ones(keep.sum(),bool))
            same(np.flatnonzero(keep)[small[0]],info[0]);same(small[2],info[2])
            np.testing.assert_allclose(small[1],info[1],atol=1.e-12,rtol=0)
        features[i]=info
        for j,k in enumerate('MQT'):
            pairs,weights=ordine(info,np.eye(3)[j])
            lib[k][0][h:end]=pairs;lib[k][1][h:end]=weights
    nav=np.stack([run(m,lib[k],init,last)[0] for k in 'MQT'])
    for i in range(26,82):
        h=mo[i]+1;b=mo[i-1];end=mo[i+1]+1
        assert h-b>=18
        mix=composizione(None,None) if i<40 else composizione(nav[:,:b-init+1],z.days[init:b+1])
        pairs,weights=ordine(features[i],mix)
        lib['L'][0][h:end]=pairs;lib['L'][1][h:end]=weights
        if i>=48:rows.append([str(z.days[h].date()),str(z.days[h-1].date()),str(z.days[b].date()),len(features[i][0]),*mix,*pairs,*weights])
    return lib,nav,rows,uni
def banda(plan,start):
    ids,w=plan[:2];ne=w.copy()
    for i in range(start+1,len(w)):
        if (ids[i]==ids[i-1]).all():last=ne[i-1]
        elif (ids[i]==ids[i-1,::-1]).all():last=ne[i-1,::-1]
        else:continue
        if ((w[i]>0)==(last>0)).all() and abs(w[i]-last).max()<=.05+1e-12:ne[i]=last
    return (ids,ne,*plan[2:])
def mixplan(nucleo,alt,parte):
    u=np.asarray(parte).reshape(-1,1)
    return (np.column_stack([nucleo[0],alt[0]]),np.column_stack([(1-u)*nucleo[1],u*alt[1]]),*nucleo[2:])
def decidi(nav,base,days,months):
    assert nav.shape==(13,len(days)) and base.shape==(5,len(days))
    assert np.all(base[:,0]==10000) and np.all(base>0)
    grad=C.choice(nav,months)[0][0]
    vol=np.std(base[0,-63:]/base[0,-64:-1]-1,ddof=1)*np.sqrt(252)
    scale=min(1.,.25/max(vol,1.e-10))
    rates=np.log(base[1:,-1]/10000)*365.2425/(days[-1]-days[0]).days
    dd=(1-base[[1,3]]/np.maximum.accumulate(base[[1,3]],axis=1)).max(1)
    s=rates.reshape(2,2).mean(axis=1)-dd*.5
    x=.1+.3/(1+np.exp((s[0]-s[1])/.15))
    return grad,scale,x,*s
def crea(g,m,pp,pred):
    z,mo,keep,lib,plans=core(g,m,pp,pred)
    init,st,en,last=mo[27],mo[48],mo[-1],mo[80]
    D=plans['D'];F=plans['F']
    B=plans['B']=banda(F,init)
    plans['C']=banda(D,init)
    altri,navm,righe,uni=libero(m,z,mo,keep)
    plans.update(altri);L=plans['L']
    internals=[(F,'base'),(B,'base'),(B,'ritardo'),(L,'base'),(L,'ritardo')]
    hplans=[tuple(x[j] for x in lib) for j in range(13)]
    hh=[(p,'base') for p in hplans]
    def simstart(p,sc):
        v,f=run(m,p,init,last,sc)
        assert keep[f['id']].all() and (f['day']<last).all()
        return v
    rows=np.stack([simstart(p,sc) for p,sc in internals+hh])
    base=rows[:5];nav=rows[5:]
    seg=np.zeros(z.n,int);vol=np.ones(z.n);mix=np.zeros(z.n)
    tab=[]
    for i in range(48,82):
        h,b,e=mo[i],mo[i-1],mo[i+1]
        assert h-b>=18
        dec=decidi(nav[:,:b-init+1],base[:,:b-init+1],z.days[init:b+1],mo[27:i]-init)
        grad,scale,x,sb,sl=dec
        seg[h:e]=grad;vol[h:e]=scale;mix[h:e]=x
        if i in (48,60,72,81):
            for j,(p,sc) in enumerate(internals+hh+[(plans[k],'base') for k in 'MQT']):
                v,f=run(m,p,init,b,sc)
                same(v,(rows[j] if j<18 else navm[j-18])[:b-init+1])
        tab.append([str(z.days[h].date()),str(z.days[b].date()),h-b,C.keys[grad],scale,x,sb,sl])
    hist=tuple(x[seg,np.arange(z.n)] for x in lib)
    plans.update(V=W.scale(B,vol),G=mixplan(B,hist,.25),A=mixplan(D,L,.25),J=mixplan(B,L,.25),N=mixplan(B,L,mix))
    assert set(plans)==set(controls)|set(test)
    for k,p in plans.items():
        ids,w=p[0][st:en],p[1][st:en]
        assert np.r_[keep,True,True][ids].all() and np.all(w>=0) and np.all(w.sum(1)<=1+1e-10)
    return z,mo,keep,plans,tab,righe,uni,rows,navm
