"""L04P4. Analisi per decisione, bersaglio, campione e calibrazione."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd,subprocess
for f in ['locked','input','eq17']:subprocess.run(['sha256sum','--quiet','-c','p4/'+f+'.sha256'],check=True)
def blocks(L):
    rng=np.random.default_rng(24075+L)
    idx=(rng.integers(0,34,size=(10000,(33+L)//L,1))+np.arange(L))%34
    n=np.zeros((10000,34));np.add.at(n,(np.arange(10000)[:,None],idx.reshape(10000,-1)[:,:34]),1)
    return n
W={L:blocks(L) for L in (3,6)}
def ci(t,delta):
    d=dict(delta=delta.mean())
    for L,w in W.items():
        a=w@np.bincount(t,delta,minlength=34);b=w@np.bincount(t,minlength=34);good=b>0
        lo,hi=np.quantile(a[good]/b[good],[.025/3,1-.025/3]) if good.any() else (np.nan,np.nan)
        d.update({'lo'+str(L):lo,'hi'+str(L):hi,'nan'+str(L):sum(~good)})
    return d
def diagnose(sel):
    for scope,test in [('active',s!=0),('veto',gate)]:
        use=sel&ok&test
        if not use.any():continue
        outcome=np.where(ex[use],1+(s[use]*y[use]<0).astype(int),0)
        truth=np.eye(3)[outcome]
        joint=a['joint'][use];prob=a['prob'][use]
        loss=((joint-truth[:,None,:])**2).sum(2)
        for j,k in enumerate(a['models']):
            p=joint[:,j];idx=outcome>0
            brier.append(dict(m=m,g=g,scope=scope,model=k,n=len(p),ext=idx.sum(),small=p[:,0].mean(),same=p[:,1].mean(),rev=p[:,2].mean(),
                 obs_small=truth[:,0].mean(),obs_same=truth[:,1].mean(),obs_rev=truth[:,2].mean(),
                 brier_ext=np.mean((prob[:,j,0]-idx)**2),brier_turn=np.mean((prob[idx,j,1]-truth[idx,2])**2) if idx.any() else np.nan,
                 brier=loss[:,j].mean(),**ci(t[use],loss[:,3]-loss[:,j])))
            if j in [0,3]:
                for f,kind in enumerate(['small','same','turn']):
                    for b in range(5):
                        take=np.minimum((5*p[:,f]).astype(int),4)==b
                        if take.any():cal.append(dict(m=m,g=g,scope=scope,model=k,outcome=kind,lo=b/5,n=take.sum(),est=p[take,f].mean(),obs=truth[take,f].mean()))
    for r1 in [0,1]:
        for p1 in [0,1]:
            v=sel&gate&(a['R']==r1)&(a['P']==p1)
            h=v&pair
            cells.append(dict(m=m,g=g,P=p1,R=r1,n=v.sum(),known=(v&ok).sum(),small=(v&ok&~ex).sum(),stay=(v&ex&(s*y>0)).sum(),turn=(v&ex&(s*y<0)).sum(),
                pair=h.sum(),saved=(h&(s*y>0)).sum(),missed=(h&(s*y<0)).sum()))
def score(sel):
    b=np.flatnonzero(pair);p=prev[b];st=u[b]==u[p]
    old=S[p]==u[p];old0=S[b]==u[b]
    x=np.flatnonzero(sel&ex)
    df=pd.DataFrame(dict(t=t[x],f=fam[x]));w=1/df.groupby(['t','f']).f.transform('size')
    w=(w/w.groupby(df.t).transform('sum')).to_numpy()
    for j,k in enumerate(names):
        call=C[:,j];right=call[b]==u[b];earlier=call[p]==u[p]
        scores=[np.average(call[x][u[x]==h]==h,weights=w[u[x]==h]) for h in (1,-1)]
        hit=(~st)&earlier&right;orig=(~st)&old&old0
        change=sel&(call!=S)
        rec=dict(m=m,g=g,target=target,method=k,n=sel.sum(),known=(sel&ok).sum(),ext=len(x),
            BA=np.mean(scores)*100,stable=sum(st),reversed=sum(~st),false=sum(st&(earlier!=right)),harm=sum(st&earlier&~right),
            exact=sum(hit),lost=sum(orig&~hit),gained=sum(~orig&hit),oldOKstable=sum(st&old),oldOKrev=sum(~st&old),
            harmS=sum(st&old&~right),exactS=sum(~st&old&right),right2=sum(right),changes=sum(change),days=len(set(t[change])),families=len(set(fam[change])),
            known_changes=sum(change&ok),small_changes=sum(change&ok&~ex),saved=sum(change&ex&(s*y>0)),missed=sum(change&ex&(s*y<0)),
            affected_pairs=sum(change[b]|change[p]),lost_1=sum(orig&~hit&change[p]),lost_2=sum(orig&~hit&change[b]),gained_1=sum(~orig&hit&change[p]),gained_2=sum(~orig&hit&change[b]))
        rows.append(rec)
        if target!='Q':continue
        base=main[(main.m==m)&(main.g==g)&(main.method==k)].iloc[0]
        for field in ['BA','false','harm','exact','lost','gained']:np.testing.assert_allclose(rec[field],base[field],atol=1e-7,rtol=0.)
        if k not in ('PR','RiskPR') or g!='A2_dec':continue
        for d in np.unique(t[change]):
            h=(t==d)&change;z=np.where(h,S,call)
            a1=z[b]==u[b];a2=z[p]==u[p];now=(~st)&a1&a2
            omit.append(dict(m=m,g=g,method=k,date=dates[d],n=sum(h),known=sum(h&ok),families=len(set(fam[h])),stay=sum(h&ex&(s*y>0)),turn=sum(h&ex&(s*y<0)),
                false_without=sum(st&(a1!=a2)),harm_without=sum(st&a2&~a1),exact_without=sum(now),lost_without=sum(orig&~now),gained_without=sum(~orig&now)))
        for h in np.flatnonzero(change):
            private.append(dict(m=m,method=k,date=dates[t[h]],ticker=r['names'][int(X[h,1])],family=fam[h],prior=int(s[h]),actual=y[h],p_small=a['joint'][h,3,0],p_stay=a['joint'][h,3,1],p_turn=a['joint'][h,3,2],as_second=int(pair[h]),as_first=int(np.any(pair&(prev==h)))))
main=pd.read_csv('p4/summary.csv')
rows=[];cells=[];omit=[];private=[];brier=[];cal=[]
for m in ('TR','USA','EU'):
    r=dict(np.load('priv2/'+m+'.npz'));a=dict(np.load('privP4/'+m+'.npz'));prev=np.load('priv4/'+m+'.npz')['prev']
    C=a['calls'];names=a['labels'];X=r['X'];t=X[:,-1].astype(int);fam=X[:,2].astype(int);s=a['s'];gate=a['gate'];S=C[:,0];dates=r['dates']
    for target,y in [('Q',np.load('priv3/y'+m+'.npy')),('EQ17',np.load('privP3/eq'+m+'.npz')['y'])]:
        ok=np.isfinite(y);ex=ok&(abs(y)>=.03);u=np.sign(y)
        for g in ['A2_dec','cat']:
            sel=(r['bits'][-1]&(1<<list(r['groups']).index(g)))!=0
            pair=sel&ex&(prev>=0)&sel[prev]&ex[prev]
            score(sel)
            if target=='Q':diagnose(sel)
for fn,z in [('origins',rows),('cells',cells),('omit',omit),('brier',brier),('calibration',cal)]:pd.DataFrame(z).to_csv('p4/'+fn+'.csv',index=False,float_format='%.10g')
pd.DataFrame(private).to_csv('privP4/decisions.csv',index=False,float_format='%.12g')
print('CHECKS_OK')
