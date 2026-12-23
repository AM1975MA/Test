"""L04P3. Generate forecasts before evaluation. Run from archive root."""
import os,sys,subprocess
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import numpy as np,pandas as pd
from pathlib import Path
sys.path.insert(0,'p2')
from network import unit,build
from forecast import obs,ridge
out=Path('privP3');out.mkdir(exist_ok=True)
areas=['TR','USA','EU']
events='v3 join lost rotate wave stall dissent newwave reversewave'.split()
models='B D P DP DR'.split()
labels='S V3 Hold Stop StopV3 B D P DP DR Half DPV3'.split()
def ratio(x,n):return x/np.maximum(n,1)
def graph(z,mask):
    h=unit(z); a=(h.T@h).round(10)
    a[(a<.5)|(a>=.95)]=-2
    a[~mask]=-2;a[:,~mask]=-2
    np.fill_diagonal(a,-2)
    ix=np.argsort(-a,axis=1,kind='stable')[:,:10]
    block=np.zeros_like(a,bool);np.put_along_axis(block,ix,np.take_along_axis(a,ix,axis=1)>0,axis=1)
    return block,a
def series(c,v,sign):
    seq,rev,_,valid,regular,*_=build(c,v)
    r=np.diff(np.log(c),axis=0);fit=r[:120]
    active=np.isfinite(fit).sum(0)>=100
    sig=np.nanstd(fit[:,active],axis=0);active[active]=sig>1e-8
    fit=fit[:,active];z=np.zeros_like(r)
    z[:,active]=np.nan_to_num((r[:,active]-np.nanmean(fit,0))/np.nanstd(fit,0)).clip(-6,6)
    mask=np.array([active&(np.isfinite(x).sum(0)>=36) for x in np.split(r[-120:],3)])
    # use support known by the end of each pair. The first pair never sees the third window
    dyn=[];logs=[];groups=[]
    for h in (0,1):
        common=mask[h]&mask[h+1];i=60+40*h
        old,_=graph(z[i:i+40],common);cur,rho=graph(z[i+40:i+80],common)
        add=cur&~old;drop=old&~cur;keep=cur&old
        n0,n1,plus,minus,still=[b.sum(1) for b in (old,cur,add,drop,keep)]
        mean=ratio((cur*rho).sum(1),n1)
        dyn.extend([n1/10,mean,plus/10,minus/10,ratio(still,n0+n1-still)])
        logs.extend([common.sum(),n0.sum(),n1.sum(),plus.sum(),minus.sum(),still.sum(),(mean*n1).sum()])
        if h==0:
            # equal-weight recent movements known at d-1, groups frozen at d-41
            for b in [add,drop,keep]:
                dest,src=np.nonzero(b)
                for t in (0,1):
                    x=np.tanh(z[140+t*20:160+t*20].sum(0)/np.sqrt(20))
                    y=ratio(np.bincount(dest,x[src],minlength=len(x)),b.sum(1))*sign
                    dyn.append(y)
                    if t==1:groups.append(y)
    sign=sign*valid
    A=seq*sign[:,None,None];R=rev*sign[:,None,None]
    mid=A[:,:,1:].mean(2);v3=(mid[:,:4].mean(1)<0)&(mid[:,4:].mean(1)>=0)
    B=np.column_stack([sign,A[:,:4,:3].mean(1),A[:,4:,:3].mean(1),v3])
    ca=A[:,4:6,2].mean(1);cb=A[:,6:,2].mean(1)
    def prop(u):
        a=u[:,4:6].mean(1);b=u[:,6:].mean(1)
        before=(a.mean(1)<0)&(ca>=0)
        wave=before&(cb<0);stall=before&(cb>=0);diss=(b.mean(1)<0)&(cb>=0)
        newwave=before&(groups[0]<0)
        return np.column_stack([a,b,ca,cb,wave,stall,diss,newwave]),[wave,stall,diss,newwave]
    P,e=prop(A[:,:,3:]);R,f=prop(R)
    join=dyn[13]>0;lost=dyn[14]>0
    E=np.column_stack([v3,join,lost,join&lost,*e,f[0]])&(sign[:,None]!=0)
    D=np.column_stack(dyn)
    return seq,sign,regular,E,[B,np.c_[B,D],np.c_[B,P],np.c_[B,D,P],np.c_[B,D,R]],logs
def run(m):
    q=dict(np.load('privP/'+m+'_data.npz'))
    o,c,v,cut,ids,ptr=[q[k] for k in ['o','c','v','cut','ids','ptr']]
    base=np.load('priv4/'+m+'.npz');S=base['calls'][:,0];prev=base['prev']
    r=np.load('priv2/'+m+'.npz');dates=pd.read_csv('s3/time'+m+'.csv')
    assert np.array_equal(cut,dates['first']) and np.array_equal(r['dates'],dates.date[21:])
    assert np.array_equal(ids[ptr[21]:],r['X'][:,1]) and np.array_equal(base['keys'],r['X'][:,[1,-1]])
    assert np.array_equal(base['day'],np.repeat(cut[21:],np.diff(ptr)[21:]))
    old=np.load('privP2/'+m+'.npz');seq=old['seq'];ref=np.load('privP2/'+m+'_solo.npz')
    arr=[];hist=[];cursor=0;probs=np.full((len(S),5),np.nan)
    for j,d in enumerate(cut):
        pos=slice(ptr[j],ptr[j+1]);ix=ids[pos];assert len(np.unique(ix))==len(ix)
        sign=np.zeros(len(ix),np.int8)
        if j>0 and cut[j-1]+19<d:
            y=obs(o[:d],c[:d],v[:d],cut[j-1],ix)
            sel=np.isin(ix,ids[ptr[j-1]:ptr[j]])&np.isfinite(y)&(np.abs(y)>=.03)
            sign[sel]=np.sign(y[sel])
        a,s,reg,E,Z,net=series(c[d-181:d,ix],v[d-40:d,ix],sign)
        np.testing.assert_allclose(a,seq[pos],atol=2e-10,rtol=0.)
        graphs.append([m,dates.date[j],d,d-81,d-41,d-1,len(ix),*net])
        arr.append((s,reg,E,Z))
        if j<21:continue
        while cursor<j and cut[cursor]+19<d:
            p=ids[ptr[cursor]:ptr[cursor+1]];ori=arr[cursor][0]
            y=obs(o[:d],c[:d],v[:d],cut[cursor],p)
            ok=(ori!=0)&np.isfinite(y)&(abs(y)>=.03)
            if ok.any():hist.append((cursor,ok,(y[ok]*ori[ok]<0).astype(float)))
            cursor+=1
        y=np.concatenate([h[2] for h in hist]);counts=[len(h[2]) for h in hist]
        w=np.repeat(1/(len(hist)*np.array(counts)),counts)
        assert np.isclose(w.sum(),1) and len(hist)>=6 and min(y.sum(),len(y)-y.sum())>=10
        assert max(cut[k]+19 for k,_,_ in hist)<d
        row=np.flatnonzero(s)+ptr[j]-ptr[21]
        times.append([m,dates.date[j],d,d-1,cut[j-1]+19,cut[hist[-1][0]]+19,len(hist),len(y),len(row),len(ix)])
        if len(row):
            for h in range(5):
                A=np.concatenate([arr[k][3][h][ok] for k,ok,_ in hist])
                probs[row,h],b=ridge(A,y,w,Z[h][s!=0])
                coefs.append([m,dates.date[j],models[h],*b])
        if j%10==0:print(m,j,flush=True)
    s,regular,E=[np.concatenate([x[k] for x in arr[21:]]) for k in range(3)]
    for x,y in [(s,old['orient']),(regular,old['regular']),(E[:,0],ref['events'][:,2]),(E[:,4:7],ref['events'][:,[4,5,7]]),(S,ref['calls'][:,0])]:np.testing.assert_array_equal(x,y)
    active=s!=0
    assert np.array_equal(np.isfinite(probs),np.broadcast_to(active[:,None],probs.shape))
    gate=active&(prev>=0)&(S[prev]==s)&(S!=s)
    V=E[:,0]; masks=[np.zeros(len(s),bool),V,active,gate,gate&V,*[gate&(p<2/3) for p in probs.T],gate&(probs[:,3]<.5),gate&V&(probs[:,3]<2/3)]
    calls=np.where(np.column_stack(masks),s[:,None],S[:,None])
    assert (abs(calls)==1).all() and np.array_equal(calls[:,1],ref['calls'][:,11])
    np.savez_compressed(out/(m+'.npz'),calls=calls,labels=labels,models=models,events=events,E=E,s=s,regular=regular,gate=gate,probs=probs)
    print(m,len(S),gate.sum(),flush=True)
if __name__=='__main__':
    subprocess.run('sha256sum --quiet -c p3/input.sha256'.split(),check=True)
    graphs=[];times=[];coefs=[]
    for m in areas:run(m)
    for name,data,cols in [('graphs',graphs,'m date cut end1 end2 end3 n'.split()+[k+str(j) for j in (1,2) for k in 'eligible old now add drop kept strength_sum'.split()]),('trace',times,'m date cut last prev_end train_end months train active rows'.split()),('coeff',coefs,['m','date','model']+['b'+str(i) for i in range(35)])]:
        pd.DataFrame(data,columns=cols).to_csv('p3/'+name+'.csv',index=False,float_format='%.10g')
