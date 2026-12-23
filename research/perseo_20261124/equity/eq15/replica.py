"""EQ15. Esegue soltanto le decisioni salvate, senza alcuna stima."""
from pathlib import Path
import numpy as np,pandas as pd,sys
D=Path('tmp15');R=Path('eq15')
code=Path('eq11/conti.py').read_text().split(' parts=[]')[0]
code=code.replace("def run():","def run(tag):").replace("'tmp11/motore.so'","'tmp15/motore.so'").replace("O=Path('eq11')","O=Path('eq15')")
code=code.replace(" P=dict(np.load('tmp201/piani_TR.npz'));Z=dict(np.load(T/'segnali.npz'))", """ B=Path('esecuzione')/tag if tag in ('A','C') else T
 P=dict(np.load(B/'piani.npz' if B!=T else 'tmp201/piani_TR.npz'));Z=dict(np.load(B/'segnali.npz'))""")
code=code.replace("'tmp11/olc.npz'","B/'olc.npz'").replace("'tmp/prices_TR.npz'","D/'senzaQ.npz' if tag=='NQ' else D/'prezzi.npz' if tag in ('H','K') else 'tmp12/prices_TR.npz'").replace(" q['risk_mode']"," q['risk_mode']") 
code=code.replace(" q['risk_mode']=", """ if B!=T:q['dist']=np.load('tmp12/'+tag+'/dist_TR.npy')
 if tag=='K':
  K=dict(np.load(D/'fissi.npz'));P['w'][:91,4]=K['w'];P['alert'][:91]=K['alert'];q['dist']=np.load(D/'freno2024.npy')
 if tag=='M':q['dist']=np.load(D/'senzaQ.npz')['dist']
 if tag in ('S','V'):q['dist']=np.load('tmp12/C/dist_TR.npy')
 if tag=='V':
  other=np.load('esecuzione/C/piani.npz')
  for l,k in enumerate([0,4]):
   same=(np.sort(P['ids'][:91,k],axis=-1)==np.sort(other['ids'][:,k],axis=-1)).all(-1)
   P['alert'][:91,l]=np.where(same,other['alert'][:,l],0)
 q['risk_mode']=""")
code+="""
 initial_dist=q['dist']
 for name in (['P','L'] if tag in ('H','C','A','K') else ['P']):
  q['dist']=initial_dist
  limits=limitsP if name=='P' else limitsL
  base=dict(np.load(B/(name+'.npz')))
  eq10=dict(np.load('tmp10/apertura_'+name+'.npz'))
  for label in ([tag,'F24','F26'] if tag=='H' and name=='P' else [tag]):
   if label in ('F24','F26'):q['dist']=np.load(D/('freno20'+label[1:]+'.npy'))
   for start_m in ([0,48] if label==tag else [0]):
    bas=base if start_m==0 else eq10
    offsets=np.r_[0,np.cumsum(bas['sizes'])]
    nb=bas['nav'].shape[1]
    ref=(start_m==0 or tag=='H') and label==tag and tag in ('H','C','A')
    paths=[];fills=[];sizes=[];audit=[];daily=[]
    for j in (range(91) if name=='P' and tag in ('H','K','C','A') else [90]):
     for b in (range(3) if label==tag else [1]):
      for s in (range(4) if j==90 else [0,3]):
       row,nav,f,ac=test(b,j,s,m[start_m],n-1,'main')
       x=nav[m[start_m:]]
       er=np.nan
       if ref:
        ii=(j*nb+b)*4+s;sl=slice(offsets[ii],offsets[ii+1])
        er=max(abs(x-bas['nav'][j,b,s]))
        assert er<1e-5,(label,name,j,b,s,er)
        for col in ['day','id','quantity','stop','price','fee']:
         np.testing.assert_allclose(f[col],bas['qty' if col=='quantity' else col][sl],atol=1e-8,rtol=0)
       audit.append([j,b,s,er,len(f),row['errore']])
       row.update(ramo=label,partenza=start_m,indice=j)
       results.append(row)
       if j==90:
        daily.append(nav[m[start_m]:])
        if s==0:
         for lo,hi in [(i,min(i+12,82)) for i in range(start_m,82,12)]+([(0,48),(48,82),(0,82)] if start_m==0 else [(48,82)]):
          v=nav[m[lo]:m[hi]+1];ret=v[-1]/v[0];mask=(f['day']>=m[lo])&(f['day']<m[hi])
          yr=str(2020+lo//12) if hi-lo<=12 else {48:'20-23',82:'24-26' if lo==48 else '20-26'}[hi]
          windows.append([label,name,models[b],start_m,yr,days[m[lo]],days[m[hi]],ret-1,ret**(365.2425/(days[m[hi]]-days[m[lo]]).days)-1,1-min(v/np.maximum.accumulate(v)),mask.sum(),v[0],v[-1]])
       paths.append(x);sizes.append(len(f));fills.append(f)
    ff=np.concatenate(fills)
    np.savez_compressed(D/f'{label}_{name}_{start_m}.npz',m=m[start_m:],key=np.array(audit)[:,:3].astype(int),date=days.values[m[start_m:]],nav=paths,sizes=sizes,fills=ff,daily=daily)
    checks.append([label,name,start_m,len(paths),len(ff),ref,max(t[3] for t in audit),max(t[5] for t in audit)])
    print(checks[-1],flush=True)
 return results,windows,checks
"""
exec(code)
allr,allw,allc=([],[],[])
for tag in ['H','C','A','K','NQ','M','S','V']:
 res,win,chk=run(tag)
 allr+=res;allw+=win;allc+=chk
pd.DataFrame(allr).to_csv(D/'conti.csv',index=False)
pd.DataFrame(allw,columns='ramo conto modello partenza periodo dal al rendimento cagr dd ordini iniziale finale'.split()).to_csv(R/'annuali.csv',index=False)
pd.DataFrame(allc,columns='ramo conto partenza conti eseguiti confronto_originali errore_nav errore_saldo'.split()).to_csv(R/'audit.csv',index=False)
