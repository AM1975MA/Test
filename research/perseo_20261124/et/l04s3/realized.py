"""Solo diagnosi ex post. Non esportare i valori realizzati fra i predittori."""
from sector import prices,sector,beta,center,np,pd
from pathlib import Path
import subprocess
subprocess.run('sha256sum --quiet -c s3/locked.sha256'.split(),check=True)
rows=[];switch=[];add=[];hist=[]
def ratio(x,y):return x/y if y else np.nan
def ba(pos,call,w):
    return 50*(ratio(w@(pos&call),w@pos)+ratio(w@(~pos&~call),w@~pos))
for m in ['TR','EU','USA']:
    ref=np.load('priv2/'+m+'.npz');x=ref['X'];t=x[:,-1].astype(int)
    fam=x[:,2].astype(int);key=t*(1+fam.max())+fam
    pred=np.load('priv3/pred'+m+'.npz');a=np.load('run/'+m+'20.npy',mmap_mode='r')[pred['idx']]
    dates,names,o,c,v=prices(m)
    c[c<=0]=np.nan
    ret=np.diff(np.log(c),axis=0,prepend=np.nan)
    realized=np.full((len(t),3),np.nan)
    cov=0
    for j in range(34):
        sel=t==j;ids=a[sel,2].astype(int);i=int(a[sel,1][0])
        axes=pd.Index(ids).get_indexer(pred['axes']);assert (axes>=0).all()
        w=1/np.bincount(fam[sel])[fam[sel]]
        u=ret[i-120:i,ids]
        M=((np.nan_to_num(u)@w)/((np.isfinite(u)@w).clip(1)))[:,None]
        B=beta(u,M)
        _,H=sector(u,M,axes,B)
        y=a[sel,8];market=B*(np.nan_to_num(y)@w)/max(np.isfinite(y)@w,1)
        np.testing.assert_allclose(market,a[sel,5],atol=1.e-10)
        e=y-market
        if not np.isfinite(e[axes]).all():continue
        sect=(e[axes]-np.mean(e[axes]))@H
        realized[sel]=np.c_[market,sect,e-sect]
        np.testing.assert_allclose(realized[sel].sum(1),y,atol=1e-10,equal_nan=True)
        cov+=1
    print(m,'date complete per i nove riferimenti',cov)
    y=np.expm1(a[:,8]);p=y>0;ex=np.isfinite(y)&(abs(y)>=.03)
    idkey=t*len(names)+a[:,2].astype(int)
    prev=pd.Index(idkey).get_indexer(idkey-len(names))
    q=pred['pq'][:,0,:,1]
    sigs={'M':q[:,1]>=q[:,0],'S':q[:,2]>=q[:,0],'R':q[:,4]>=q[:,0],
          'SR':q[:,6]>=q[:,0],'MSR':q[:,7]>=q[:,0],'D':q[:,7]>=.5,'Rold':a[:,11]>=0}
    def weights(ix):
        w=1/np.bincount(key[ix])[key[ix]]
        w/=np.bincount(t[ix],w)[t[ix]]
        return w/w.sum()
    for g in ['cat','common','O_dec','O_10','A2_dec','F7']:
        sel=ref['bits'][-1]&(1<<list(ref['groups']).index(g))>0
        for system,real,pr in [('MSR',realized,pred['msr']),('MGR',a[:,5:8],pred['mgr'])]:
            use=sel&ex&np.isfinite(real).all(1);w=weights(use)
            for k,which in enumerate(system):
                rr=real[use,k];ss=pr[use,k];total=a[use,8];pos=p[use]
                rows.append(dict(m=m,g=g,system=system,component=which,n=use.sum(),dates=len(np.unique(t[use])),
                    same_sign=100*w@((rr>=0)==pos),sign_lost_without=100*w@(((total-rr)>=0)!=pos),
                    direct_BA=ba(pos,ss>=0,w),realized_BA=ba(pos,rr>=0,w),forecast_own_BA=ba(rr>=0,ss>=0,w)))
        for tag,call in sigs.items():
            same=sel&(prev>=0)&sel[prev]
            moved=call!=call[prev]
            both=same&ex&ex[prev]
            actual=p!=p[prev]
            switch.append(dict(m=m,g=g,model=tag,pairs=same.sum(),changed=(same&moved).sum(),
              pct=100*ratio((same&moved).sum(),same.sum()),both=both.sum(),reversed=(both&actual).sum(),
              recognized=(both&actual&moved).sum(),false_reversals=(both&~actual&moved).sum()))
            for yr in [2024,2025,2026]:
                use=sel&ex&((t//12)==yr-2024)
                hist.append(dict(m=m,g=g,model=tag,year=yr,n=use.sum(),BA=ba(p[use],call[use],weights(use))))
        for group in ['MSR','MGR']:
            use=sel&ex;w=weights(use);pr=pred[group.lower()][use]
            b=[50]+[ba(p[use],pr[:,[j for j in range(3) if l&(1<<j)]].sum(1)>=0,w) for l in range(1,8)]
            for k,which in enumerate(group):
                h=1<<k
                value=sum((b[i+h]-b[i])*(1/3 if i in (0,7-h) else 1/6) for i in range(8) if not i&h)
                add.append(dict(m=m,g=g,system=group,component=which,raw_phi=value))
for label,d in [('realized',rows),('switch',switch),('raw',add),('year_model',hist)]:
    pd.DataFrame(d).to_csv('s3/'+label+'.csv',index=False,float_format='%.10g')
