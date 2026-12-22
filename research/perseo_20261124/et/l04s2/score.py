"""Esiti dopo il congelamento. Conteggi per linea e misure ponderate distinti."""
import pandas as pd,numpy as np,subprocess
subprocess.run(['sha256sum','--quiet','-c','s2/locked.sha256'],check=True)
def rat(x,y):return np.divide(x,y,out=np.full(np.broadcast(x,y).shape,np.nan),where=y>0)
def ba(v):return 50*(rat(v[...,0],v[...,1])+rat(v[...,2],v[...,3]))
def write(rows,path):pd.DataFrame(rows).to_csv(path,index=False,float_format='%.9g')
def contrast(b):
    return {'A2-common':b['A2_dec']-b['common'],'O-common':b['O_dec']-b['common'],
    'interaction':b['HH']-b['HL']-b['LH']+b['LL'],'F7-cat':b['F7']-b['cat']}
catalog=[];individual=[];summary=[];annual=[];overlap=[];bands=[];rerank=[];paired=[]
for m in ['TR','EU','USA']:
    data=np.load('priv2/'+m+'.npz')
    X,bits,groups,dates=[data[k] for k in ('X','bits','groups','dates')]
    yr=np.array([int(t[:4]) for t in dates])
    ids=[100*k+j for k in range(3) for j in range(71,101)]+[0]
    a=np.load('et172/'+m+'20.npy',mmap_mode='r')
    ix=X[:,0].astype(int)
    mon=X[:,-1].astype(int)
    fam=X[:,2].astype(int)
    np.testing.assert_array_equal(a[ix,2],X[:,1])
    np.testing.assert_array_equal(a[ix,0],24+mon)
    y=np.expm1(a[ix,8])
    ok=np.isfinite(y);pos=y>0;up=X[:,4]>=0;ex=ok&(abs(y)>=.03);nz=ok&(y!=0)
    np.save('priv2/y'+m+'.npy',y)
    def mask(g):return (bits&(1<<list(groups).index(g)))>0
    for g,h in [('F7','O_10'),('F7','rep10'),('F7','U109'),('F7','O_dec'),('F7','A2_dec'),('U109','O_10'),('rep10','O_10'),('O_pre','O_10'),('A0_dec','A2_dec'),('A0_10','A2_10'),('V_dec','A2_dec'),('B_dec','A2_dec')]:
        u,v=mask(g)[-1],mask(h)[-1]
        overlap.append(dict(m=m,g=g,h=h,n=u.sum(),other=v.sum(),both=(u&v).sum(),months=len(np.unique(mon[u&v]))))
    arrays={};metrics={}
    for g in groups:
        b,l=np.nonzero(mask(g))
        day=b*34+mon[l]
        def counts(which):
            return np.bincount(day[which],minlength=91*34).reshape(91,34)
        def conf(which):
            lines=l[which];d=day[which];key=d*(1+fam.max())+fam[lines]
            v=1/np.bincount(key)[key]
            w=v/np.bincount(d,v)[d]
            true=pos[lines];call=up[lines]
            return np.stack([np.bincount(d,w*t,minlength=91*34).reshape(91,34)
                   for t in (true&call,true,~true&~call,~true)],axis=-1)
        ext=conf(ex[l]);allnz=conf(nz[l])
        n=counts(slice(None));obs=counts(ok[l]);strong=counts(ex[l]);rise=counts(ex[l]&pos[l])
        calls=counts(ex[l]&up[l]);correct=counts(ex[l]&(pos[l]==up[l]))
        arrays[g]=(ext,allnz,n,obs,strong,rise,calls,correct)
        for period in ['full',2024,2025,2026]:
            keep=np.ones(34,bool) if period=='full' else yr==period
            E,A,N,O,S,P,C,H=[v[:,keep].sum(1) for v in arrays[g]]
            d=dict(n=N,obs=O,missing=N-O,nz=counts(nz[l])[:,keep].sum(1),ext=S,rise=P,down=S-P,
                up_calls=C,correct=H,dates=(strong[:,keep]>0).sum(1),both=((rise>0)&(strong>rise))[:,keep].sum(1),
                incidence=100*rat(S,O),up_share=100*rat(P,S),raw=100*rat(H,S),
                tpr=100*rat(E[:,0],E[:,1]),tnr=100*rat(E[:,2],E[:,3]),BA=ba(E),BA_nz=ba(A),balance=100*rat(2*P-S,O))
            if period=='full':
                metrics[g]=d
                for j,u in enumerate(ids):
                    row=dict(m=m,group=g,basket=u,**{k:v[j] for k,v in d.items()})
                    if j==90:catalog.append(row)
                    else:individual.append(row)
            else:annual.append(dict(m=m,group=g,year=period,**{k:v[-1] for k,v in d.items()}))
        del b,l,day
    np.savez_compressed('priv2/months'+m+'.npz',**{g:np.concatenate([v[:,:,None] if v.ndim==2 else v for v in vals],axis=2) for g,vals in arrays.items()})
    for g,d in metrics.items():
        row=dict(m=m,group=g)
        for k,v in d.items():
            w=v[:90]
            row[k]=np.nanmedian(w) if np.isfinite(w).any() else np.nan
        row.update(usable=np.isfinite(d['BA'][:90]).sum(),above50=(d['BA'][:90]>50).sum())
        summary.append(row)
    comp=contrast({g:d['BA'] for g,d in metrics.items()})
    for g in ['A0_dec','B_dec','V_dec','AO_dec','A2_10','O_10','AO_10','B_10','V_10','R10','RV10']:
        comp[g+'-common']=metrics[g]['BA']-metrics['common']['BA']
    def pr(name,v):
        w=v[:90];good=w[np.isfinite(w)]
        paired.append(dict(m=m,contrast=name,cat=v[90],n=len(good),med=np.median(good),q1=np.quantile(good,.25),q3=np.quantile(good,.75),positive=(good>0).sum(),negative=(good<0).sum()))
    for label,v in comp.items():pr(label,v)
    for g in ['R10','RV10']:
        def complete(tag):
            _,_,n,o,s,p,_,_=arrays[tag]
            return (n==10)&(o==10),2*p-s,p,s-p
        valid0,v0,p0,d0=complete('O_10');valid,v,p,d=complete(g)
        valid &=valid0
        def scaled(x):return 10*rat((x*valid).sum(1),valid.sum(1))
        pr('balance_'+g,scaled(v-v0))
        for j,u in enumerate(ids):
            rerank.append(dict(m=m,basket=u,group=g,months=valid[j].sum(),better=((v>v0)&valid)[j].sum(),worse=((v<v0)&valid)[j].sum(),
             up0=scaled(p0)[j],down0=scaled(d0)[j],up=scaled(p)[j],down=scaled(d)[j],baseline=scaled(v0)[j],score=scaled(v)[j],diff=scaled(v-v0)[j]))
    def contrasts(ids):
        return contrast({g:ba(v[0][-1][ids].sum(-2)) for g,v in arrays.items()})
    rng=np.random.default_rng(17205)
    drop=[contrasts(np.flatnonzero(yr!=y)) for y in [2024,2025,2026]]
    for size in [3,6]:
        starts=rng.integers(0,34,size=(5000,(34+size-1)//size))
        idx=((starts[:,:,None]+np.arange(size))%34).reshape(5000,-1)[:,:34]
        for tag,vals in contrasts(idx).items():
            low,high=np.nanquantile(vals,[.025/4,1-.025/4])
            bands.append(dict(m=m,contrast=tag,block=size,estimate=comp[tag][-1],low=low,high=high,
             invalid=(~np.isfinite(vals)).sum(),omit24=drop[0][tag],omit25=drop[1][tag],omit26=drop[2][tag]))
write(catalog,'s2/catalog.csv');write(annual,'s2/year.csv');write(summary,'s2/baskets.csv')
write(paired,'s2/paired.csv');write(bands,'s2/bands.csv');write(overlap,'s2/overlap.csv')
write(individual,'priv2/baskets.csv');write(rerank,'priv2/rerank.csv')
write([r for r in rerank if r['basket']==0],'s2/rerank.csv')
tr=pd.DataFrame(catalog).query("m=='TR'").set_index('group')
assert tr.loc['cat','ext']==12957 and abs(tr.loc['cat','BA']-55.4884)<.001
assert tr.loc['F7','ext']==46 and abs(tr.loc['F7','BA']-48.48)<.01
print(tr[['n','obs','ext','rise','both','incidence','tpr','tnr','BA','BA_nz']].round(2))
