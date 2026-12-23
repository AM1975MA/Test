"""L04P3. Stesso precedente, propagazione, probabilità e obiettivi rettificati."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['input','locked']:subprocess.run(['sha256sum','--quiet','-c','p3/'+f+'.sha256'],check=True)
def blocks(L):
    rng=np.random.default_rng(23103+L)
    idx=(rng.integers(0,34,size=(10000,(33+L)//L,1))+np.arange(L))%34
    n=np.zeros((10000,34));np.add.at(n,(np.arange(10000)[:,None],idx.reshape(10000,-1)[:,:34]),1)
    return n
W={L:blocks(L) for L in (3,6)}
def ci(s,n,K):
    d=dict(delta=s.sum()/n.sum() if n.sum() else np.nan)
    for L,w in W.items():
        a=w@s;b=w@n;good=b>0
        lo,hi=np.quantile(a[good]/b[good],[.025/K,1-.025/K]) if good.any() else (np.nan,np.nan)
        d.update({'lo'+str(L):lo,'hi'+str(L):hi,'nan'+str(L):sum(~good)})
    return d
def by(t,z=None):return np.bincount(t,z,minlength=34)
def common(sel,y,target):
    ok=np.isfinite(y);ex=ok&(np.abs(y)>=.03);u=np.sign(y)
    b=np.where(sel&ex&(prev>=0)&sel[prev]&ex[prev])[0]
    p=prev[b];st=u[b]==u[p];old=C[p,0]==u[p];t=M[b]
    x=np.where(sel&ex)[0]
    # Duplicate implementation for validation of the original BA, with equal family and date weights
    df=pd.DataFrame(dict(t=M[x],f=fam[x]));w=1/df.groupby(['t','f']).f.transform('size')
    w=(w/w.groupby(df.t).transform('sum')).to_numpy()
    for j,k in enumerate(names):
        right=C[b,j]==u[b];earlier=C[p,j]==u[p]
        scores=[np.average(C[x,j][u[x]==h]==h,weights=w[u[x]==h]) for h in (1,-1)]
        h=st&old&~right;miss=~st&old&~right;fix=st&~old&right
        h0=st&old&(C[b,0]!=u[b]);m0=~st&old&(C[b,0]!=u[b])
        rows.append(dict(m=m,g=g,target=target,method=k,n=sel.sum(),known=(sel&ok).sum(),ext=len(x),
            BA=np.mean(scores)*100,nstable=sum(st),nrev=sum(~st),false=sum(st&(earlier!=right)),harm=sum(st&earlier&~right),
            exact=sum(~st&earlier&right),oldOKstable=sum(st&old),oldOKrev=sum(~st&old),oldErrStable=sum(st&~old),
            harmS=h.sum(),fixS=fix.sum(),missS=miss.sum(),exactS=sum(~st&old&right),right2=sum(right),changes=sum(sel&(C[:,j]!=C[:,0])),
            L2=2*h.sum()+miss.sum(),L1=h.sum()+miss.sum()))
        if target=='Q':
            for cost in [1,2]:
                d=cost*(h.astype(float)-h0)+(miss.astype(float)-m0)
                risk.append(dict(m=m,g=g,method=k,cost=cost,n=old.sum(),**ci(by(t,100*d),by(t,old),1)))
    if target=='Q':
        for q in rows[-len(names):]:
            a=orig.query("m==@m and g==@g").set_index('method').loc[q['method']]
            for field in ['BA','false','harm','exact']:np.testing.assert_allclose(q[field],a[field],atol=1e-7,rtol=0.)
def diag(sel,y):
    ok=np.isfinite(y);ex=ok&(abs(y)>=.03);opposite=(s*y<0)&ex
    for scope,mask in [('active',sel&(s!=0)),('gate',sel&gate)]:
        ii=np.flatnonzero(mask&ex);t=M[ii];truth=opposite[ii]
        loss=(prob[ii]-truth[:,None])**2
        for j,k in enumerate(a['models']):
            brier.append(dict(m=m,g=g,scope=scope,model=k,n=len(ii),actual=truth.mean(),pred=prob[ii,j].mean(),brier=loss[:,j].mean(),
                 **ci(by(t,loss[:,3]-loss[:,j]),by(t),4)))
        for j,k in enumerate(a['events']):
            for tag,flag in [('all',ok),('ext',ex)]:
                use=mask&flag;ev=a['E'][:,j];pos=use&ev;neg=use&~ev
                z=np.zeros(34);w=np.zeros(34)
                for d in np.unique(M[use]):
                    dif=[]
                    for h in (-1,1):
                        ix=(M==d)&(s==h);x=pos&ix;v=neg&ix
                        if x.any() and v.any():dif.append(opposite[x].mean()-opposite[v].mean())
                    if dif:z[d]=100*np.mean(dif);w[d]=1
                patterns.append(dict(m=m,g=g,scope=scope,event=k,sample=tag,n=pos.sum(),rev=opposite[pos].sum(),rest=neg.sum(),restrev=opposite[neg].sum(),dates=w.sum(),**ci(z,w,9)))
    for k in ['B','DP','DR']:
        p=prob[:,list(a['models']).index(k)]
        for tag,mask in [('low',p<.5),('mid',(p>=.5)&(p<2/3)),('high',p>=2/3)]:
            v=gate&sel&mask;ix=v&ex
            cal.append(dict(m=m,g=g,model=k,band=tag,total=v.sum(),known=(v&ok).sum(),ext=ix.sum(),rev=opposite[ix].sum(),risk=p[ix].mean() if ix.any() else np.nan))
orig=pd.read_csv('p3/summary.csv')
rows=[];brier=[];patterns=[];risk=[];cal=[];data=[]
for m in ('TR','USA','EU'):
    r=np.load('priv2/'+m+'.npz');a=dict(np.load('privP3/'+m+'.npz'));prev=np.load('priv4/'+m+'.npz')['prev']
    C=a['calls'];names=a['labels'];M=r['X'][:,-1].astype(int);fam=r['X'][:,2];s=a['s'];gate=a['gate'];prob=a['probs']
    y=np.load('priv3/y'+m+'.npy');f=np.load('privP3/eq'+m+'.npz')['y']
    for g in ['A2_dec','cat']:
        sel=(r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0
        common(sel,y,'Q');common(sel,f,'EQ17');diag(sel,y)
        ok=np.isfinite(y);ok2=np.isfinite(f);both=sel&ok&ok2
        def state(y):return np.where(abs(y)>=.03,np.sign(y),0)
        data.append(dict(m=m,g=g,n=sel.sum(),before=(sel&ok).sum(),after=(sel&ok2).sum(),gained=(sel&ok2&~ok).sum(),lost=(sel&ok&~ok2).sum(),different=(both&(abs(y-f)>1e-8)).sum(),reclassified=(both&(state(y)!=state(f))).sum()))
for fn,z in [('origins',rows),('brier',brier),('patterns',patterns),('loss',risk),('quality',data),('calibration',cal)]:
    pd.DataFrame(z).to_csv('p3/'+fn+'.csv',index=False,float_format='%.10g')
print('CHECKS_OK')
