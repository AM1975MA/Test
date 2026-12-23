"""Traduzione per maschera. Le sole sorgenti USA nuove sono i ranghi calcolati in rank*.py."""
from pathlib import Path
import numpy as np,pandas as pd,sys
exec(Path('eq14/ampio.py').read_text().split('for m in M:')[0])
D=Path('tmp19');R=Path('eq19')
base='base' in sys.argv
arch='replica' in sys.argv
restricted=pd.Index(arrays('USA')['names'])
frames={'H149':usa}
if not base and not arch:
 f=pd.read_csv(D/'rank.csv').sort_values(['date','rank'])
 assert not f.duplicated(['date','ticker']).any() and f.ticker.isin(past.columns).all()
 frames.update(R149=f,R76=f[f.ticker.isin(restricted)])
rows=[];views=[];exposure=[]
for m in (['TR'] if base or arch else ['TR','EU','USA']):
 a=arrays(m) if arch else np.load('tmp17/'+('TR2' if m=='TR' else m)+'.npz')
 names=pd.Index(a['names']);assert names.equals(pd.Index(arrays(m)['names']))
 c=pd.DataFrame(a['close'],columns=names,index=pd.DatetimeIndex(a['dates']))
 z=pd.read_csv(T/f'equivalenti{m}.csv',parse_dates=['formazione','data'])
 orig=np.load(T/f'storico{m}.npz')
 if m=='TR':
  mm=np.load('esecuzione/C/segnali.npz')['masks'];g=np.load('esecuzione/C/piani.npz')['r']
  raw=np.load(T/'prima/plans_TR_NO_CLUSTER.npz');ix=np.load(T/'test_CM.npz')['ix']
  pre=raw['plan'][g][:,raw['ix'].searchsorted(ix),:2].astype(int)
 else:
  mm=np.ones((1,len(names)),bool);g=np.array([0]);pre=orig['U109'][None]
 np.testing.assert_array_equal(pre[-1],orig['U109'])
 L=len(mm);res={k:np.empty((L,82,2),dtype=int) for k in ['HL',*frames]};res['U109']=pre
 assert len(z)==82
 for j,row in z.iterrows():
  d=row.formazione;mo=str(d)[:7];ids=rc[m][mo];h=c[c.index<d].tail(400)
  alts=[ids[mask[ids]] for mask in mm]
  local=np.stack([x[:2] for x in alts]);res['HL'][:,j]=local
  assert h.index.max()<d<=row.data and np.array_equal(local[-1],orig['HL'][j])
  cache={}
  for k,frame in frames.items():
   r=frame[frame.date.str[:7]==mo].head(2)
   assert len(r)==2 and r.date.nunique()==1,(m,k,mo,len(r))
   tick=tuple(r.ticker);know=pd.Timestamp(r[['score_date','known']].max().max())
   assert know<pd.Timestamp(r.date.iloc[0])
   pick=np.full((L,2),-1);errlog=np.full((L,2),np.nan);corrlog=errlog.copy()
   if m!='USA' and know<d:
    if tick not in cache:
     _,cache[tick]=tracking(h,past[past.index<d].tail(400),m,d,list(tick),names.isin(names[ids]))
    e=cache[tick]
    for i in [0,1]:
     err=e['err'+str(i)].fillna(np.inf).to_numpy();rho=e['proxycorr'+str(i)].to_numpy()
     aa=np.where(mm,err,np.inf);pos=np.argmin(aa,1)
     ok=(err[pos]<=.75)&(rho[pos]>=.75)&((aa==err[pos,None]).sum(1)==1)
     pick[ok,i]=pos[ok];errlog[ok,i]=err[pos[ok]];corrlog[ok,i]=rho[pos[ok]]
   elif m=='USA' and k!='H149' and know<d:
    # Il mercato di riferimento resta sui 76. I 149 non sono disponibili sul conto regionale.
    s=frames['R76'];pair=s[s.date.str[:7]==mo].head(2)
    assert pd.Timestamp(pair[['score_date','known']].max().max())<d
    pick[0]=names.get_indexer(pair.ticker);assert (pick>=0).all()
   ok=pick>=0
   for b,alt in enumerate(alts):
    line=pick[b]
    for i in [0,1]:
     if line[i]<0 or line[i]==line[1-i]:
      ok[b,i]=False;line[i]=alt[i] if alt[i]!=line[1-i] else next(t for t in alt if t!=line[1-i])
   assert (pick[:,0]!=pick[:,1]).all() and mm[np.arange(L)[:,None],pick].all()
   res[k][:,j]=pick
   for b in range(L):
    rows.append([m,k,g[b],mo,d,row.data,know,*tick,*names[pick[b]],*ok[b],*errlog[b],*corrlog[b]])
   views.append([m,k,mo,know<d,*tick,*names[pick[-1]],ok[-1].sum(),(ok.sum(1)==2).sum(),ok.sum(),L])
 if arch:
  for key in ['HL','H149']:np.testing.assert_array_equal(res[key],np.load(T/'rose.npz')[key])
  print('replica originale 91 x 82 x HL e H149 OK',flush=True);continue
 if 'R149' in res and m!='USA':
  # Riscontro a pari copertura. Dove anche una sola fonte non completa la coppia, entrambe usano HL.
  sub=pd.DataFrame([x for x in rows if x[0]==m and x[1] in ('R149','R76')])
  both=np.logical_and.reduce([sub[sub[1]==k][[11,12]].all(axis=1).to_numpy().reshape(82,L).T for k in ['R149','R76']])
  for k in ['R149','R76']:res['C'+k[1:]]=np.where(both[:,:,None],res[k],res['HL'])
  for b in range(L):exposure.append([m,g[b],both[b].sum(),(both[b]&(res['R149'][b]!=res['R76'][b]).any(1)).sum()])
 if m=='USA':del res['R149']
 fn='pairs_base' if base else ('pairs' if m=='TR' else 'pairs_'+m)
 np.savez(D/(fn+'.npz'),**res)
 print(fn,res.keys(),flush=True)
if not base and not arch:
 pd.DataFrame(rows,columns='area metodo paniere mese formazione conto noto usa1 usa2 titolo1 titolo2 diretto1 diretto2 err1 err2 rho1 rho2'.split()).to_csv(D/'traccia.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 pd.DataFrame(views,columns='area metodo mese disponibile usa1 usa2 titolo1 titolo2 tradotti coppie_complete titoli n'.split()).to_csv(R/'copertura.csv',index=False)
 pd.DataFrame(exposure,columns='area paniere comuni diverse'.split()).to_csv(R/'comuni.csv',index=False)
