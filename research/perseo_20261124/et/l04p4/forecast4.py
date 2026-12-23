"""L04P4. Run from archive root. The forecasting path never opens EQ17 or the test labels."""
import os,sys,subprocess
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd
from pathlib import Path
sys.path.insert(0,'p2')
from forecast import obs,ridge
from network import unit
out=Path('privP4');out.mkdir(exist_ok=True)
models=['Base','P','R','PR']
labels='S StopV3 P R PR Own Legacy NotPR PR30 PR70 Risk RiskPR'.split()
def graph(z,mask):
    h=unit(z);a=np.around(h.T@h,10)
    a[(a<.5)|(a>=.95)]=-2
    a[~mask]=-2;a[:,~mask]=-2
    np.fill_diagonal(a,-2)
    ix=np.argsort(-a,axis=1,kind='stable')[:,:10]
    block=np.zeros_like(a,bool);np.put_along_axis(block,ix,np.take_along_axis(a,ix,axis=1)>0,axis=1)
    return block
def data(c,v,A,s,last):
    assert len(c)==181 and len(v)==40
    r=np.diff(np.log(c),axis=0);fit=r[:120]
    active=np.isfinite(fit).sum(0)>=100
    dev=np.nanstd(fit[:,active],axis=0);active[active]=dev>1e-8
    fit=fit[:,active];z=np.zeros_like(r)
    z[:,active]=np.nan_to_num((r[:,active]-np.nanmean(fit,0))/np.nanstd(fit,0)).clip(-6,6)
    mask=active&(np.isfinite(r[-80:]).reshape(2,40,-1).sum(1)>=36).all(0)
    old=graph(z[-80:-40],mask);new=graph(z[-40:],mask)
    n0,n1,keep=[f.sum(1) for f in (old,new,old&new)]
    own=(v>0).all(0)&np.isfinite(r[-40:]).all(0)
    good=new[:,own].sum(1)
    persist=keep/n0.clip(1);ratio=good/n1.clip(1)
    spec=np.column_stack([n0,n1,keep,good,own]).astype(np.int16)
    valid=active&(np.isfinite(r[-40:]).sum(0)>=36)
    s=s*valid
    x=A*s[:,None,None];k=x[:,:,1:].mean(2)
    back=(k[:,:4].mean(1)<0)&(k[:,4:].mean(1)>=0)
    vol=np.std(np.nan_to_num(r[-40:]),axis=0)
    B=np.column_stack([s,np.tanh(10*abs(last)),np.tanh(50*vol),x[:,:4,:3].mean(1),x[:,4:,:3].mean(1),back])
    P=np.column_stack([n0/10,n1/10,persist,back*persist])
    R=np.column_stack([own,ratio,own*ratio,back*own*ratio])
    assert np.isfinite(B).all()
    return s,spec,back,[B,np.c_[B,P],np.c_[B,R],np.c_[B,P,R]]
def run(m):
    q=dict(np.load('privP/'+m+'_data.npz'))
    o,c,v,cut,ids,ptr=[q[k] for k in ['o','c','v','cut','ids','ptr']]
    ref=np.load('priv4/'+m+'.npz');S=ref['calls'][:,0];prev=ref['prev']
    r=np.load('priv2/'+m+'.npz');dates=pd.read_csv('s3/time'+m+'.csv')
    assert np.array_equal(cut,dates['first']) and np.array_equal(r['dates'],dates.date[21:])
    assert np.array_equal(ids[ptr[21]:],r['X'][:,1]) and np.array_equal(ref['keys'],r['X'][:,[1,-1]])
    assert np.array_equal(ref['day'],np.repeat(cut[21:],np.diff(ptr)[21:]))
    seq=np.load('privP2/'+m+'.npz')['seq'];p3=np.load('privP3/'+m+'.npz')
    net=pd.read_csv('p3/graphs.csv').query('m==@m').reset_index(drop=True)
    arr=[];hist=[[],[]];cursor=0;prob=np.full((len(S),4,2),np.nan)
    for j,d in enumerate(cut):
        pos=slice(ptr[j],ptr[j+1]);ix=ids[pos];assert len(np.unique(ix))==len(ix)
        last=np.zeros(len(ix))
        if j>0 and cut[j-1]+19<d:
            y=obs(o[:d],c[:d],v[:d],cut[j-1],ix)
            sel=np.isin(ix,ids[ptr[j-1]:ptr[j]])&np.isfinite(y)&(np.abs(y)>=.03)
            last[sel]=y[sel]
        s,spec,V,Z=data(c[d-181:d,ix],v[d-40:d,ix],seq[pos],np.sign(last).astype('int8'),last)
        assert np.array_equal(spec[:,:3].sum(0),net.loc[j,['old2','now2','kept2']].values)
        arr.append((s,spec,V,Z))
        if j<21:continue
        while cursor<j and cut[cursor]+19<d:
            p=ids[ptr[cursor]:ptr[cursor+1]];ori=arr[cursor][0]
            y=obs(o[:d],c[:d],v[:d],cut[cursor],p)
            ok=(ori!=0)&np.isfinite(y);ext=abs(y)>=.03
            for b,valid,target in [(0,ok,ext),(1,ok&ext,y*ori<0)]:
                if valid.any():hist[b].append((cursor,valid,target[valid].astype(float)))
            cursor+=1
        row=np.flatnonzero(s)+ptr[j]-ptr[21]
        for b,hh in enumerate(hist):
            y=np.concatenate([h[2] for h in hh]);counts=[len(h[2]) for h in hh]
            w=np.repeat(1/(len(hh)*np.array(counts)),counts)
            assert np.isclose(w.sum(),1) and len(hh)>=6 and min(y.sum(),len(y)-y.sum())>=10
            assert max(cut[k]+19 for k,_,_ in hh)<d
            times.append([m,dates.date[j],b,d,d-1,cut[j-1]+19,cut[hh[-1][0]]+19,len(hh),len(y),int(y.sum()),len(row),len(ix)])
            if len(row):
                for h in range(4):
                    X=np.concatenate([arr[k][3][h][ok] for k,ok,_ in hh])
                    prob[row,h,b],beta=ridge(X,y,w,Z[h][s!=0])
                    coefs.append([m,dates.date[j],b,models[h],*beta])
    s,spec,V=[np.concatenate([x[k] for x in arr[21:]]) for k in range(3)]
    legacy=p3['regular'];n0,n1,keep,good,own=spec.T
    valid=(n0>=3)&(n1>=3)
    P=valid&(keep*2>=n0);R=(n1>=3)&(good*5>=n1*4)&(own==1);PR=P&R
    gate=(s!=0)&(prev>=0)&(S[prev]==s)&(S!=s)&V
    assert np.array_equal(gate,p3['gate']&p3['E'][:,0]) and np.array_equal(s,p3['s'])
    assert np.array_equal(np.isfinite(prob),np.broadcast_to((s!=0)[:,None,None],prob.shape))
    e=prob[:,:,0];rev=prob[:,:,1];joint=np.stack([1-e,e*(1-rev),e*rev],axis=2)
    assert np.allclose(joint[s!=0].sum(2),1)
    risk=(joint[:,3,1]-joint[:,3,2])>=.10
    veto=np.column_stack([np.zeros(len(s)),np.ones(len(s)),P,R,PR,own,P&legacy,~PR,
          R&valid&(keep*10>=3*n0),R&valid&(keep*10>=7*n0),risk,risk&PR]).astype(bool)&gate[:,None]
    calls=np.where(veto,s[:,None],S[:,None])
    assert np.array_equal(calls[:,1],p3['calls'][:,4]) and (abs(calls)==1).all()
    np.savez_compressed(out/(m+'.npz'),calls=calls,labels=labels,models=models,spec=spec,s=s,regular=legacy,gate=gate,P=P,R=R,joint=joint,prob=prob)
    print(m,len(S),int(gate.sum()),flush=True)
if __name__=='__main__':
    subprocess.run('sha256sum --quiet -c p4/input.sha256'.split(),check=True)
    times=[];coefs=[]
    for m in ['TR','USA','EU']:run(m)
    pd.DataFrame(times,columns='m date stage cut last prev_end train_end months train positive active rows'.split()).to_csv('p4/trace.csv',index=False)
    for m in ['TR','USA','EU']:
        pd.DataFrame([x for x in coefs if x[0]==m],columns=['m','date','stage','model']+['b'+str(k) for k in range(19)]).to_csv('p4/coef_'+m+'.csv',index=False,float_format='%.11g')
