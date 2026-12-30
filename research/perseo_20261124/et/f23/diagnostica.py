"""F23. Confronti appaiati sulle proposte comuni del conto g. Una riga per sottoinsieme."""
import numpy as np,pandas as pd
from pathlib import Path
from stima import distanze,pesi,pick,scegli,Q,R
from criteri import G
out=Path('f23/risultati')
events=[];horizons=[];decision=[];errors=[];calib=[];runs=[]
def save(rr,s):pd.DataFrame(rr).to_csv(out/(s+'.csv'),index=False,float_format='%.10g')
def mse(u,v):return np.mean((u-v)**2)
def mae(u,v):return np.mean(abs(u-v))
def gain(u,v):return 100*(1.-u/v) if v>0 else np.nan
def spaced(k,ix,step):
    last=-1000
    for i in ix:
        if k[i]>=last+step:
            yield i
            last=k[i]
def kernel_base(x,Y,tm,k,mo):
    # Verifica supplementare di C isolata contro lo stesso stimatore con 26 ingressi.
    d=distanze(x[:,:26],x[:,:26])
    pp=np.full((len(x),3,5),np.nan);sel=np.full((len(x),5),np.nan)
    for t in np.unique(tm):
        ii=np.flatnonzero(k+26<=mo[t]);now=np.flatnonzero(tm==t)
        if len(ii)<12:continue
        j=pick(pp,Y,ii)
        pp[now]=np.stack([pesi(d[np.ix_(now,ii)],a)@Y[ii] for a in range(3)],axis=1)
        sel[now]=pp[now,j]
    return sel
for m in ('TR','USA','EU'):
  with np.load(f'sim8/{m}_mercato.npz') as ar:mo=ar['mo']
  with np.load(f'sim3/{m}_nav.npz') as ar:
    for g in G:
      u=ar[f'lungo_{g}_c1_H'][mo];forti=u[1:]/u[:-1]>=1.1
      for sc in ['c1','c2']:
        with np.load(f'sim23/{m}_{g}_{sc}_rami.npz') as a:z=a['z'];y=a['y']
        with np.load(f'sim23/{m}_{g}_{sc}_fit.npz') as a:r=dict(a)
        h,k=z[:,:2].astype(int).T
        tm=np.searchsorted(mo,h,'right')-1;t=np.searchsorted(mo,k,'right')-1
        Y=y[:,2];p=r['pred'];st=r['st'];cond=(st[:,0]>0)|(st[:,1]>0)
        valid=np.isfinite(p[:,0,-1])&np.isfinite(Y[:,-1])
        idx=dict(area=m,scenario=sc)
        base=kernel_base(r['x'],Y,tm,k,mo)
        pp={'media':r['mean'],'H':p[:,0],'A':p[:,1],'B':p[:,2],'C':p[:,3],'K26':base,'Csolo':p[:,4],'D':p[:,5]}
        prev=dict(zip(pp,['media','media','H','A','B','media','K26','C']))
        qs=dict(zip(['H','A','B','C','Csolo','D','E'],r['scelte'].T))
        qs['griglia']=np.array([scegli(a,b,None,True) for a,b in zip(st,pp['D'])])
        periodi={'82':t>=0,'36':(t>=24)&(t<60),'ord':(t>=24)&(t<47)&~forti[t],'fuori':(t<24)|(t>=60)}
        if g=='FULL':
            means=np.full((len(k),6),np.nan);prob=np.full(len(k),np.nan)
            observed=np.c_[y[:,:,-1],y[:,2,-1]-y[:,0,-1]]
            forecast=np.c_[r['phase'][:,:,-1],r['phase'][:,2,-1]-r['phase'][:,0,-1]]
            for i,month in enumerate(tm):
                for j,hor in enumerate([*R,21]):
                    ready=k+hor+5<=mo[month]
                    if ready.sum()<12:continue
                    means[i,j]=observed[ready,j].mean()
                    if j==2:prob[i]=(observed[ready,j]>0).mean()
            np.testing.assert_allclose(means[:,2],r['mean'][:,-1],atol=1.e-8)
            for tag,mask in periodi.items():
                for j,hor in enumerate([*R,'5a21']):
                    take=mask&np.isfinite(forecast[:,j])&np.isfinite(observed[:,j])&np.isfinite(means[:,j])
                    v=observed[take,j];pr=forecast[take,j];ref=means[take,j]
                    horizons.append(dict(**idx,periodo=tag,orizzonte=hor,n=len(v),vantaggio=v.mean(),mediana=np.median(v),positivi=(v>0).sum(),
                        mse=mse(v,pr),mae=mae(v,pr),mse_media=mse(v,ref),riduzione=gain(mse(v,pr),mse(v,ref))))
                ii=np.flatnonzero(mask&valid);v=Y[ii,-1]
                for a,lab in enumerate(('B','C','Csolo')):
                    pos,neg,up,down=r['stats'][ii,a,-1].T
                    bounds=r['bounds'][ii,-1]
                    calib.append(dict(**idx,periodo=tag,regola=lab,n=len(ii),p_positiva=pos.mean(),positivi=(v>0).mean(),media_pos=v[v>0].mean(),media_neg=-v[v<0].mean(),
                        guadagno_stimato=up.mean(),perdita_stimata=down.mean(),brier=mse(pos,v>0),brier_media=mse(prob[ii],v>0),
                        mae_pos=mae(up[v>0],v[v>0]),mae_neg=mae(down[v<0],-v[v<0]),
                        **({**{'q'+str(q):b.mean() for q,b in zip((5,25,50,75,95),bounds.T)},
                            'copertura90':np.mean((v>=bounds[:,0])&(v<=bounds[:,-1])),'copertura50':np.mean((v>=bounds[:,1])&(v<=bounds[:,-2])),
                            'sopra95':(v>bounds[:,-1]).sum(),'sotto5':(v<bounds[:,0]).sum()} if lab=='C' else {})))
        for tag,mask in periodi.items():
            if g!='FULL' and tag=='fuori':continue
            for stato in (['tutte','calma','stallo','distanziate'] if g=='FULL' else ['tutte']):
                ok=mask&valid
                if stato=='calma':ok&=st[:,0]>0
                if stato=='stallo':ok&=st[:,1]>0
                ii=np.flatnonzero(ok)
                if stato=='distanziate':ii=np.array(list(spaced(k,ii,21)),int)
                if not len(ii):continue
                meta=dict(**idx,periodo=tag,stato=stato,n=len(ii))
                v=Y[ii,-1]
                for lab,u in pp.items():
                    vv=u[ii,-1];err=mse(v,vv)
                    e0=mse(v,pp['media'][ii,-1]);e1=mse(v,pp[prev[lab]][ii,-1])
                    dat=dict(**meta,regola=lab,mse=err,mae=mae(v,vv),mse4=mse(Y[ii,1:],u[ii,1:]),rid_media=gain(err,e0),
                        rid_H=gain(err,mse(v,pp['H'][ii,-1])),contro=prev[lab],rid_precedente=gain(err,e1),meglio=int(err<min(e0,mse(v,pp['H'][ii,-1]))-1e-8))
                    if g=='FULL':errors.append(dat)
                    else:runs.append(dict(**dat,gruppo=g))
                if g!='FULL':continue
                best=Y[ii].max(1);partial=(best>np.maximum(v,0)+1e-7)
                events.append(dict(**meta,con_vicini=(r['peer'][ii]>0).sum(),variante_C=(r['pick'][tm[ii],3]>0).sum(),
                    D_media=(r['pick'][tm[ii],5]==0).sum(),D_meta=(r['pick'][tm[ii],5]==1).sum(),D_modello=(r['pick'][tm[ii],5]==2).sum(),
                    positivi=(v>0).sum(),vantaggio=v.mean(),mediana=np.median(v),intermedia_migliore=partial.sum(),extra_intermedia=(best-np.maximum(v,0)).mean(),
                    attivabili=(cond[ii]&(st[ii,3]>0)&(st[ii,2]==0)).sum()))
                for lab,q in qs.items():
                    level=(q[ii]*4).astype(int);delta=Y[ii,level]-v
                    decision.append(dict(**meta,regola=lab,**{'q'+str(j*25):int((level==j).sum()) for j in range(5)},
                      modifiche=(level<4).sum(),migliori=(delta>1e-7).sum(),peggiori=(delta< -1e-7).sum(),
                      beneficio=delta.mean(),evitato=np.maximum(delta,0).sum(),perso=-np.minimum(delta,0).sum(),
                      vs_D=delta.mean()-(Y[ii,(qs['D'][ii]*4).astype(int)]-v).mean(),diverse_D=(q[ii]!=qs['D'][ii]).sum()))
  print(m,flush=True)
for a,name in ((events,'proposte'),(decision,'quote'),(horizons,'orizzonti'),(errors,'errori'),(calib,'distribuzione')):save(a,name)
a=pd.DataFrame(runs)
a.to_csv('sim23/previsioni_panieri.csv',index=False,float_format='%.10g')
save(pd.concat([a,a.assign(area='Totale')]).groupby(['area','scenario','periodo','regola']).agg(
    n=('gruppo','size'),vincono=('meglio','sum'),mediana_H=('rid_H','median'),mediana_media=('rid_media','median'),mediana_precedente=('rid_precedente','median')).reset_index(),'precisione_panieri')
print('OK')
