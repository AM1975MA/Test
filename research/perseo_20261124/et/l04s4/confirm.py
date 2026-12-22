"""Una sola verifica esplorativa successiva. Eseguire prima senza e poi con --score."""
import numpy as np,pandas as pd,sys,subprocess
from pathlib import Path
for file in ['input','locked']:subprocess.run(['sha256sum','-c','--quiet',f's4/{file}.sha256'],check=True)
markets=['TR','USA','EU']
if '--score' not in sys.argv:
    for m in markets:
        p=np.load('priv4/'+m+'.npz');s=p['calls'][:,0];r=p['calls'][:,1];prev=p['prev'];month=p['keys'][:,1]
        pause=(abs(p['score'][:,0])<=.2)&(s!=r)&(prev>=0)
        v=s.copy()
        for j in range(34):
            use=pause&(month==j);v[use]=v[prev[use]]
        state={};scaled=p['score'][:,0]
        for i,(ident,t) in enumerate(p['keys']):
            dt,last=state.get(ident,(-2,0))
            b=last if dt==t-1 and s[i]!=r[i] and abs(scaled[i])<=.2 else s[i]
            assert v[i]==b
            state[ident]=(t,b)
        np.save('priv4/confirm'+m+'.npy',v)
        print(m,len(v),pause.sum(),(v!=s).sum())
    sys.exit(0)
subprocess.run(['sha256sum','--quiet','-c','s4/extra.sha256'],check=True)
def calc(x):
    with np.errstate(divide='ignore',invalid='ignore'):
        return np.stack([50*(x[...,0]/x[...,1]+x[...,2]/x[...,3]),100*x[...,4]/x[...,5],100*x[...,6]/x[...,7]],-1)
def evaluate(sel):
    ii=sel&ex
    key=month[ii]*(1+fam.max())+fam[ii]
    w=1/np.bincount(key)[key]
    w/=np.bincount(month[ii],w)[month[ii]]
    jj=ii&(prev>=0)&ii[prev]
    same=up[jj]==up[prev[jj]]
    day=lambda f,v:np.bincount(month[f],v,minlength=34)
    stats=[]
    for z in methods.T:
        change=z[jj]!=z[prev[jj]]
        stats.append(np.stack([day(ii,w*up[ii]*z[ii]),day(ii,w*up[ii]),day(ii,w*~up[ii]*~z[ii]),day(ii,w*~up[ii]),
            day(jj,same&change),day(jj,same),day(jj,~same&change),day(jj,~same),day(jj,~same&change&(z[jj]==up[jj]))],axis=-1))
    return np.stack(stats,1)
rows=[];bands=[];pan=[]
for m in markets:
    pred=np.load('priv4/'+m+'.npz');prev=pred['prev'];month=pred['keys'][:,1]
    ref=np.load('priv2/'+m+'.npz');fam=ref['X'][:,2].astype(int)
    y=np.load('priv3/y'+m+'.npy');up=y>0;ex=np.isfinite(y)&(np.abs(y)>=.03)
    methods=np.column_stack([pred['calls'][:,[0,7]],np.load('priv4/confirm'+m+'.npy')])>0
    for g in ['A2_dec','cat','F7']:
        flags=(ref['bits']&(1<<list(ref['groups']).index(g)))>0
        a=evaluate(flags[-1]);total=a.sum(0);met=calc(total)
        for k,name in enumerate(['S','S20','confirm']):
            u=total[k]
            rows.append(dict(m=m,g=g,model=name,BA=met[k,0],F=met[k,1],T=met[k,2],false=u[4],stable=u[5],hit=u[6],
              reversed=u[7],exact=u[8],precision=100*u[6]/(u[4]+u[6]) if u[4]+u[6] else np.nan))
        if g!='A2_dec':continue
        samples=np.stack([calc(evaluate(sel).sum(0)) for sel in flags[:-1]])
        d=samples[:,2]-samples[:,0]
        ok=(d[:,0]>=-2)&(d[:,1]<0)&(d[:,2]>=-5)
        pan.append(dict(m=m,n=np.isfinite(d).all(1).sum(),win=ok.sum(),dBA=np.nanmedian(d[:,0]),dF=np.nanmedian(d[:,1]),dT=np.nanmedian(d[:,2])))
        rng=np.random.default_rng(17208)
        for L in [3,6]:
            ix=((rng.integers(0,34,size=(10000,(34+L-1)//L))[:,:,None]+np.arange(L))%34).reshape(10000,-1)[:,:34]
            res=calc(a[ix].sum(1))
            for k,b in enumerate(['S','S20']):
                for j,metric in enumerate(['BA','F','T']):
                    v=res[:,2,j]-res[:,k,j];lo,hi=np.nanpercentile(v,[2.5,97.5])
                    bands.append(dict(m=m,base=b,L=L,metric=metric,delta=met[2,j]-met[k,j],lo=lo,hi=hi,missing=np.isnan(v).sum()))
x=pd.DataFrame(rows)
control=pd.read_csv('s4/summary.csv').rename(columns={'method':'model'})
q=x.merge(control,on=['m','g','model'],suffixes=('_new','_old'));assert len(q)==18
for t in ['BA','F','T','false','hit','precision']:
    np.testing.assert_allclose(q[t+'_new'],q[t+'_old'],atol=1.e-7,equal_nan=True)
for f,out in [('confirm',rows),('confirm_bands',bands),('confirm_baskets',pan)]:
    pd.DataFrame(out).to_csv('s4/'+f+'.csv',index=False,float_format='%.10g')
