from stima import *
import supplemento35 as old
import hashlib
base=['BP','TEMPI','RELATIVA','REL_R']
rules='META USCITA ATTESA RIENTRO CAMBIO PURO FISSA DINAMICA CODA QUANTILI RETE RETE_D MEDIA MEDIA_D COPPIA PROPORZIONE SECONDA INSIEME PARI'.split()
names=base+rules
scenes=old.scene[:5]
def storico(g,m,end,z,d,fer,state,dist):
    src,_=old.liq.R.proposte(z,d,fer,state,dist,end)
    with np.load(old.q/f'run_{g}_{m}.npz') as ar:
        w=ar['pesi'];ids=ar['ids'];u=ar['U']
        ctrl=[ar['v0'][:3]]+[ar[f'v{j}'][ar[f'r{j}'][:3]] for j in range(1,5)]
        fills=[[a.decode() if isinstance(a,bytes) else str(a) for a in ar[f'impronte{j}'][ar[f'r{j}'][:3]]] for j in range(5)]
    out={}
    for i,k in enumerate(base[:3]):
        pl=list(src['BP' if i==0 else 'TEMPI']);pl[1]=pl[1].copy();pl[1][:-1]=w[i]
        np.testing.assert_array_equal(ids[i],pl[0][:-1]);out[k]=tuple(pl)
    with np.load(old.q/f'stime_{g}_{m}.npz') as ar:
        ix=ar['ix'];r=ix.searchsorted(np.arange(end),'right')-1
        cut=(ar['caduta']<=np.log(.97))&(ar['f'][:,:,12]<ar['null'][:,:,12])&(u<0)
    rel=out['RELATIVA'];pl=list(rel);pl[1]=pl[1].copy()
    pl[1][:-1]=np.minimum(rel[1][:-1],w[1]*np.where(cut[r],.5,1.))
    out['REL_R']=tuple(pl)
    return out,ctrl,fills
def modelli(rel,a,end):
    ix=a['ix'];rn=ix.searchsorted(np.arange(end),'right')-1
    age=np.arange(end)-ix[rn];short=age<5
    L,N,M=a['pred'].transpose(1,0,2,3)
    mix=.5*(L+N);T=a['quant'];q0=a['nullq'][:,None,:]
    u=a['aux'];R=a['rho'];weight=rel[1][ix]
    ok=np.isfinite(L[:,:,1])&(weight>0)
    ids=rel[0][ix]
    scoreq=np.mean(q0[:,:,::3]-T[:,:,::3],axis=2)
    extra=.0005+.02*(T[:,:,5]-T[:,:,3])+np.minimum(.003,.0015*47500/np.maximum(np.nan_to_num(u[:,:,1]),1.))
    levels=np.array([.5,1.,.3,.4])
    acts={};plans={}
    def change(n,ww):
        pl=list(rel);pl[1]=pl[1].copy();pl[1][:end]=ww;plans[n]=tuple(pl)
    def decide(n,V,correct=False,zone=0,solo=0,quant=False):
        vals=V[:,:,12:].copy()
        if quant:
            y=T[:,:,4]
            vals[:,:,0]=-.5*y-.0015-2/4750;vals[:,:,1]=-y-fee
        if correct:
            pen=.2*(V[:,:,5]-M[:,:,5])+.10*scoreq
            pen+=np.where(u[:,:,0]<=np.log(.97),.01*(M[:,:,9]-V[:,:,9].clip(0,1)),0.)
            if quant:pen=.1*scoreq
            vals=vals+pen[:,:,None]*levels-np.array([0,.001,0,.0005])
        if zone==1:vals-=.002
        if zone==2:
            prior=np.zeros_like(ok)
            prior[1:]=((ids[1:,:,None]==ids[:-1,None,:])&(V[:-1,None,:,13]>0)).any(2)
            vals-=(extra+.001*(~prior))[:,:,None]
        if solo:
            vals[:,:,[j for j in range(4) if j+1!=solo]]=-np.inf
        if quant:vals[:,:,2:]=-np.inf
        d=np.where(ok&(vals.max(2)>0),1+np.argmax(vals,2),0)
        acts[n]=d
        v=d[rn];b=age[:,None]
        f=np.select([v==1,v==2,(v==3)&(b>=2),(v==4)&(b<2)],[.5,0.,.5,0.],1.)
        change(n,rel[1][:end]*np.where(short[:,None],f,1.))
    for j,k in enumerate(rules[:4]):decide(k,L,solo=j+1)
    # Rotazione di al massimo una posizione, con ritorno al piano alla revisione successiva.
    sw=a['altpred'][:,None]-L[:,:,1]-2*fee
    passed=ok&(a['alt'][:,None]>=0)&(sw>0)
    ch=np.where(passed,sw,-np.inf).argmax(1)
    mask=passed&(ch[:,None]==np.arange(2))
    pl=list(rel);pl[0]=pl[0].copy();pl[7]=pl[7].copy()
    day,col=np.where(mask[rn]&short[:,None])
    pl[0][day,col]=a['alt'][rn[day]];pl[7][day,col]=0
    assert (pl[0][day,0]!=pl[0][day,1]).all()
    plans['CAMBIO']=tuple(pl);acts['CAMBIO']=5*mask.astype(int)
    decide('PURO',L);decide('FISSA',L,zone=1);decide('DINAMICA',L,zone=2)
    decide('CODA',L,True,2);decide('QUANTILI',L,True,2,quant=True)
    decide('RETE',N);decide('RETE_D',N,True,2);decide('MEDIA',mix);decide('MEDIA_D',mix,True,2)
    # Contributi alla varianza e dipendenza nel ribasso.
    x,y=weight.T;cov=R[:,6]
    marginal=np.stack([x*(x*R[:,4]+y*cov),y*(x*cov+y*R[:,5])],axis=1)
    danger=ok.all(1)&(((R[:,0]>.70)&(R[:,1]>.55))|((R[:,2:4].min(1)>.9)&(R[:,0]>.60)))
    weak=mix[:,:,1]<M[:,:,1]
    sel=danger[:,None]&(marginal.argmax(1)[:,None]==np.arange(2))&weak
    w=rel[1][:end]
    def prop(other):
        t=w.sum(1);a=other.sum(1)
        res=w*np.divide(a,t,out=np.ones_like(t),where=t>0)[:,None]
        res=np.where((t==a)[:,None],w,res)
        np.testing.assert_allclose(res.sum(1),a,atol=1.e-12);return res
    cp=w*np.where(short[:,None]&sel[rn],.5,1.)
    change('COPPIA',cp);change('PROPORZIONE',prop(cp))
    change('SECONDA',w*np.where(short[:,None]&danger[rn,None]&(np.arange(2)==1),.5,1.))
    together=np.minimum(cp,plans['MEDIA_D'][1][:end])
    change('INSIEME',together);change('PARI',prop(together))
    for key in rules[14:]:
        v=plans[key][1][ix]
        acts[key]=np.where(v==weight,0,np.where(v==0,2,np.where(v==weight*.5,1,6)))
    assert list(plans)==rules
    for pl in plans.values():
        assert np.all(pl[1]>=0) and np.all(pl[1].sum(1)<=1.00000001)
    return plans,np.stack([acts[k] for k in rules]),marginal
def setup(g,m):
    z,d,fer,state,dist=old.mot.setup(g,m);end=z['mo'][-1]
    with np.load(Q/f'fit_{g}_{m}.npz') as ar:a={k:ar[k] for k in ar.files if k not in ('eval','log')}
    b,cv,cf=storico(g,m,end,z,d,fer,state,dist)
    r,act,mc=modelli(b['RELATIVA'],a,end)
    return z,a,{**b,**r},act,mc,cv,cf
