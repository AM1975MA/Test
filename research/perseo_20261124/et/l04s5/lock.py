"""Dal pacchetto L04S4. Tutti gli indici sono locali al singolo mercato."""
from pathlib import Path
import numpy as np,pandas as pd,subprocess
from scipy.special import expit,logit
subprocess.run('sha256sum --quiet -c s5/input.sha256'.split(),check=True)
out=Path('priv5');out.mkdir(exist_ok=True)
pi=np.array([.25,.5,.25]);shift=.7*np.arange(-1,2)
labels=['S','M','K','D','H20','W','U']
def likelihood(j,y):
    i=rows[j];i=i[prev[i]>=0];p=prev[i]
    ok=(abs(y[i])>=.03)&(abs(y[p])>=.03)&np.isfinite(y[i])&np.isfinite(y[p])
    i=i[ok]
    if not len(i):return np.ones(3),0
    f=fam[i];weights=1/np.bincount(f)[f];weights/=weights.sum()
    ll=np.log(np.where(y[i,None]>0,expert[i],1-expert[i]))
    return np.exp(6*(ll*weights[:,None]).sum(0)),len(i)
def predict(j,y):
    # Sono disponibili solo gli esiti chiusi prima della mattina j.
    i=rows[j];p=prev[i];has=p>=0;pp=p.clip(min=0)
    known=has&(day[pp]+19<cut[j]);yy=np.full(len(p),np.nan)
    yy[known]=y[pp[known]]
    known&=np.isfinite(yy)&(yy!=0)
    a=np.where(known,yy>0,q[pp])
    a=np.where(has,a,.5)
    prior=np.stack([a,1-a],1)
    pu=expit(logit(q[i,None])+shift)
    pu[~has]=q[i[~has],None]
    e=np.stack([pu,pu[:,::-1]],1)
    probs=(prior[:,:,None]*e).sum(1)
    # Ricostruzione dalla prima data. L'ultimo esito non maturo ha likelihood unitaria.
    state=np.zeros((2,34,3));state[:,0]=pi
    hz=np.array([0.,.125]);last=-1;observed=0;lastreset=np.nan
    for b in range(j):
        if cut[b]+19<cut[j]:
            like,n=likelihood(b,y)
            state*=like
            state/=state.sum((1,2),keepdims=True)
            observed+=n;last=cut[b]+19
            if b:lastreset=state[1,0].sum()
        state[:,1:]=state[:,:-1]*(1-hz[:,None,None])
        state[:,0]=hz[:,None]*pi
    weights=np.vstack([[0.,1.,0.],pi,state.sum(1)])
    np.testing.assert_allclose(weights.sum(1),1)
    ups=np.einsum('ijk,lk->ijl',e,weights)
    rise=(prior[:,:,None]*ups).sum(1)
    rise[:,0]=q[i];rise[~has]=q[i[~has],None]
    # Joint P(avant, maintenant). L'ordre des événements est P,I,C.
    same_plus=prior[:,0,None]*ups[:,0];same_minus=prior[:,1,None]*(1-ups[:,1])
    pos=S[pp,None]>0
    ev=np.stack([np.where(pos,same_plus,same_minus),1-same_plus-same_minus,np.where(pos,same_minus,same_plus)],2)
    ev[~has]=np.nan
    assert np.min(ev[has],initial=0)>-1e-12
    np.testing.assert_allclose(ev[has].sum(2),1)
    trace=[last,observed,int(known.sum()),int(has.sum()),*weights[3],float((state[1].sum(1)*np.arange(34)).sum()),lastreset]
    return probs,rise,ev,known,yy,np.array(trace)
logs=[]
for m in ['TR','USA','EU']:
    t=np.load('priv2/'+m+'.npz');x=t['X'];fam=x[:,2].astype(int)
    a=np.load('priv4/'+m+'.npz');prev=a['prev'];day=a['day'];S,R=a['calls'][:,:2].T
    np.testing.assert_array_equal(a['keys'],x[:,[1,-1]])
    l=pd.read_csv('s3/log'+m+'.csv');cut=l.cutoff.values
    assert (l.last_exit<cut).all() and (np.diff(cut)>0).all()
    rows=[np.flatnonzero(day==k) for k in cut]
    np.testing.assert_array_equal(day,cut[x[:,-1].astype(int)])
    pq=np.load('priv3/pred'+m+'.npz')['pq']
    q=pq[:,0,2,1];q0=pq[:,0,0,1]
    assert ((q>0)&(q<1)).all() and np.array_equal(q>=q0,S>0)
    y=np.load('priv3/y'+m+'.npy')
    expert=np.full((len(x),3),np.nan);calls=np.zeros((len(x),len(labels)),dtype='int8')
    prob=np.empty((len(x),4));events=np.empty((len(x),4,3));seen=np.zeros(len(x),bool)
    for j,i in enumerate(rows):
        locked=predict(j,np.where(day+19<cut[j],y,np.nan))
        alt=predict(j,np.where(day+19<cut[j],y,-123.456))
        for u,v in zip(locked,alt):np.testing.assert_array_equal(u,v)
        expert[i],prob[i],events[i],seen[i],yy,z=locked
        assert z[0]<cut[j]
        calls[i,:4]=np.where(prob[i]>=q0[i,None],1,-1)
        calls[i,4]=a['calls'][i,4]
        calls[i,5]=S[i]
        h=i[(prev[i]>=0)&(abs(a['score'][i,0])<=.2)&(S[i]!=R[i])]
        calls[h,5]=calls[prev[h],5]
        calls[i,6]=np.where(seen[i],np.sign(yy),S[i])
        logs.append([m,l.date[j],cut[j],len(i),*z])
    assert np.array_equal(calls[:,0],S) and (abs(calls)==1).all()
    np.savez_compressed(out/(m+'.npz'),calls=calls,labels=labels,prob=prob,events=events,seen=seen,expert=expert)
    print(m,len(x),'ok')
pd.DataFrame(logs,columns='m date cut n last_exit pairs known adjacent reversal neutral persistence age posterior_reset_last'.split()).to_csv('s5/trace.csv',index=False,float_format='%.12g')
