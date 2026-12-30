"""Diagnosi successiva al piano, senza nuove regole. Quanto errore nasce nelle prime cinque sedute?"""
import numpy as np,pandas as pd
from criteri import G
from stima import distanze,pesi,pick
rows=[]
def gain(x,y):
    return 100*(1.-np.sum(x**2)/np.sum(y**2)) if np.any(y) else np.nan
for m in ('TR','USA','EU'):
  with np.load(f'sim8/{m}_mercato.npz') as ar:mo=ar['mo']
  with np.load(f'sim3/{m}_nav.npz') as ar:
    for g in G:
      u=ar[f'lungo_{g}_c1_H'][mo];forti=u[1:]/u[:-1]>=1.1
      for sc in ('c1','c2'):
        with np.load(f'sim23/{m}_{g}_{sc}_rami.npz') as a:z=a['z'];y=a['y']
        with np.load(f'sim23/{m}_{g}_{sc}_fit.npz') as a:x=a['x'];ph=a['phase']
        h,k=z[:,:2].astype(int).T
        tm=np.searchsorted(mo,h,'right')-1;t=np.searchsorted(mo,k,'right')-1
        Y=y[:,2]-y[:,0];D=distanze(x,x)
        cand=np.full((len(z),3,5),np.nan);sel=np.full(len(z),np.nan)
        for mm in np.unique(tm):
            train=np.flatnonzero(k+26<=mo[mm]);now=np.flatnonzero(tm==mm)
            if len(train)<12:continue
            j=pick(cand,Y,train)
            cand[now]=np.stack([pesi(D[np.ix_(now,train)],a)@Y[train] for a in range(3)],axis=1)
            sel[now]=cand[now,j,-1]
        ok=np.isfinite(Y[:,-1])&np.isfinite(sel)
        for tag,mask in [('82',t>=0),('36',(t>=24)&(t<60)),('ord',(t>=24)&(t<47)&~forti[t])]:
            ii=np.flatnonzero(ok&mask)
            if not len(ii):continue
            v=Y[ii,-1];a=y[ii,0,-1];b=y[ii,2,-1]
            early=ph[ii,0,-1]-a;late=ph[ii,2,-1]-ph[ii,0,-1]-v
            total=ph[ii,2,-1]-b
            np.testing.assert_allclose(early+late,total,atol=1.e-7)
            diff=sel[ii]-v;baseline=cand[ii,0,-1]-v
            # Scomposizione in pb² con termine incrociato.
            first=(early**2).mean();second=(late**2).mean();cross=2*(early*late).mean()
            assert np.isclose(first+second+cross,(total**2).mean())
            # Esclusione del maggior vantaggio contro la media.
            rem=np.argsort(baseline**2-late**2)[:-1]
            rows.append(dict(area=m,scenario=sc,gruppo=g,periodo=tag,n=len(ii),rmse5=np.sqrt(first),rmse_resto=np.sqrt(second),
                mse5=first,mse_resto=second,crociato=cross,mse21=(total**2).mean(),vantaggio5=a.mean(),vantaggio_resto=v.mean(),
                corr5_21=np.corrcoef(a,b)[0,1] if len(a)>1 and a.std()*b.std()>0 else np.nan,
                segno_stabile=((a*b)>0).sum(),rid_indiretta=gain(late,baseline),senza_migliore=gain(late[rem],baseline[rem]),
                rid_diretta=gain(diff,baseline),mae_media=np.mean(abs(baseline)),mae_diretta=np.mean(abs(diff)),mae_indiretta=np.mean(abs(late))))
  print(m,flush=True)
d=pd.DataFrame(rows)
def save(x,f):x.to_csv(f+'.csv',index=False,float_format='%.10g')
save(d[d.gruppo=='FULL'],'f23/risultati/tempi')
x=d[d.gruppo!='FULL']
save(x,'sim23/fasi_panieri')
x=x.assign(batte_indiretta=x.rid_indiretta>1.e-8,batte_diretta=x.rid_diretta>1.e-8,regge=x.senza_migliore>1.e-8)
save(pd.concat([x,x.assign(area='Totale')]).groupby(['area','scenario','periodo']).agg(
    n=('gruppo','size'),vincono_diff=('batte_indiretta','sum'),vincono_diretta=('batte_diretta','sum'),reggono=('regge','sum'),
    med_diff=('rid_indiretta','median'),med_diretta=('rid_diretta','median'),med_corr=('corr5_21','median')).reset_index(),'f23/risultati/tempi_panieri')
print('OK')
