"""Diagnosi W10 sul dimensionamento pre-apertura, scelte mensili invariate."""
from pathlib import Path
import numpy as np,pandas as pd,inspect,textwrap
import conto
from selezione import merge,draw,B
q=conto.carica('TR');d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
start=mo[48];n=len(d)
raw=np.load(B/'TR_obiettivi.npz');sc=pd.read_csv(B/'TR_scelte.csv')
lib={k:tuple(raw[k+'_'+s] for s in ('ids','weights','mode','brake','cap','shock')) for k in sc.scelta.unique().tolist()+['H_E0414','H_S11','R10_UNICA']}
for k in ('Locale','Esteso'):
    lib[k]=merge(sc[sc.selettore==k].scelta.to_list(),lib,mo,n)
src=inspect.getsource(conto.simula)
a=src.index('        if reb and all(')
b=src.index('            if intere:\n                # A parità',a)
c=src.index('        for j in sorted(pos):',b)
src=src[:a]+'''        if reb:
            force=True
            union=sorted(tar.keys()|pos.keys())
            success=all(np.isfinite(pc[k,j]) and pc[k,j]>0 for j in union)
            if success:
                equity=cash+sum(num*pc[k,j] for j,num in pos.items())
                target={j:floor(.95*equity*tar.get(j,0.)*f/pc[k,j]) for j in union}
                success=all(obs[k,j] for j in union)
                if success:
                    amount=[(target[j]-pos.get(j,0.))*op[k,j] for j in union if target[j]!=pos.get(j,0.)]
                    success=cash>=sum(x+1+abs(x)*rate for x in amount)
            if not success:
                blocked+=1
            else:
'''+textwrap.indent(src[b:c],'    ')+src[c:]
env=vars(conto).copy();exec(src,env);run=env['simula']
rows=[];orders={};curves={}
op,lo,pc,obs,_,med,div=conto.griglia('TR',True)
with np.load(B.parent/'conto_TR/barre.npz') as bars:
 opening,low,high,close,vol,_,_,observed=np.moveaxis(bars['raw'],2,0)
 valid=(observed==1)&(vol>0)&(low>0)&(high>=low)&(close>0)&(opening>0)&(opening<=high+1e-6)&(opening>=low-1e-6)
 close=np.where(valid,close,np.nan)
 np.testing.assert_allclose(pd.DataFrame(close).ffill().shift().to_numpy()[start:],pc[start:],equal_nan=True)
for k in ['R10_UNICA','Locale','Esteso','H_E0414','H_S11']:
 ids,w,mode,br,cap,shock=lib[k]
 dist=np.where(br[:,None],q['dist'],.055)
 for lag in (0,1):
    y,f,r=run('TR',ids,w,mode,dist,cap,start,n-1,lag=lag,slip=10,intere=1,shock=shock)
    t=f['day'].astype(int);j=f['id'].astype(int)
    # Confronto PC con l'ultima chiusura strettamente anteriore sugli ordini eseguiti.
    seen=pd.DataFrame(close[:,np.unique(j)]).ffill().shift().to_numpy()
    idx=np.searchsorted(np.unique(j),j)
    diff=~np.isclose(pc[t,j],seen[t,idx],rtol=1.e-7)
    assert not diff.any()
    amt=f['price']*f['qty']+f['fee']
    cash=10000.-np.bincount(t-start,amt,minlength=len(y)-1).cumsum()
    u,inv=np.unique(j,return_inverse=True)
    pos=np.zeros((len(y)-1,len(u)));np.add.at(pos,(t-start,inv),f['qty']);pos=pos.cumsum(0)
    assert cash.min()>-1.e-6 and pos.min()>=0
    np.testing.assert_allclose(y[1:],cash+(pos*op[start+1:,u]).sum(1)+(pos*div[start+1:,u]).sum(1).cumsum(),atol=1.e-7,rtol=0.)
    rows.append([k,lag,100*((y[-1]/10000)**(365.2425/(d[-1]-d[start]).days)-1),100*draw(y),y[-1],len(f),r,diff.sum()])
    orders[k+str(lag)]=f;curves[k+str(lag)]=y
out=pd.DataFrame(rows,columns='modello ritardo CAGR DD finale ordini rinvii scarti_PC'.split())
print(out.round(3));out.to_csv(B/'vigilia.csv',index=False)
np.savez_compressed(B/'vigilia_ordini.npz',**orders);np.savez_compressed(B/'vigilia_nav.npz',**curves)
