from fonti import *
import sys
sys.path.insert(0,'.')
from prova.rettifiche import carica
D=Path('tmp17');R=Path('eq18')
g=pd.read_csv(D/'residui.csv');u=pd.read_csv(D/'universo.csv');extra=[]
for area in ['TR','EU','USA']:
 y=carica(area);d=pd.DatetimeIndex(y['dates']);z=np.load(D/('TR2.npz' if area=='TR' else area+'.npz'))
 p=(y['close']>0)&(d<='2026-11-02')[:,None];post=z['close']>0
 k=~post&~p&np.maximum.accumulate(p,0)&np.maximum.accumulate(p[::-1],0)[::-1]
 symbol=u.loc[u.area==area].symbol.values
 assert (y['names']==u.loc[u.area==area].codice.values).all()
 for t in sorted(g.data.unique()):
  if pd.Timestamp(t) not in d:continue
  i=d.get_loc(t)
  for j in np.flatnonzero(k[i]):extra.append([area,y['names'][j],symbol[j],t])
df=pd.DataFrame(extra,columns=['area','codice','symbol','data'])
both=g.merge(df,how='outer',indicator=True);print(both.groupby(['area','_merge'],observed=True).size());print(both[both._merge!='both'].head(10))
both.to_csv(T/'vuoti.csv',index=False)
g.groupby(['area','data','esito']).size().unstack(fill_value=0).to_csv(R/'residui.csv')
assert set(both.loc[both._merge!='both','symbol'])=={'ZSG0.DE'}
assert (both._merge=='left_only').sum()==2 and (both._merge=='right_only').sum()==0
z=both.query("_merge=='both'").copy()
z.groupby(['area','data','esito']).size().unstack(fill_value=0).to_csv(R/'residui_interni.csv')
rr=z[z.area=='TR'];l=rr[rr.esito=='vincoli di verifica']
y=carica('TR');d=pd.DatetimeIndex(y['dates']);m=pd.Index(y['names']);olc=np.load(D/'olc.npy',mmap_mode='r')
details=[];changes=pd.read_csv(D/'variazioni.csv').query("area=='TR' and tipo=='vuoto'")
assert not (d.get_indexer(changes.data)<0).any()
good=(y['close']>0)&(d<='2026-11-02')[:,None]
internal=np.maximum.accumulate(good,0)&np.maximum.accumulate(good[::-1],0)[::-1]
print('inserimenti fuori',len(changes),sum(~internal[d.get_indexer(changes.data),m.get_indexer(changes.codice)]))
for k in l.itertuples():
 j=m.get_loc(k.codice);i=d.get_loc(k.data);raw=olc[:,j,:]
 ft=pd.read_csv(D/'ft'/(k.symbol[:-3]+'_full.csv.gz'),index_col=0).reindex(d.strftime('%Y-%m-%d')).values
 def geo(a):
  o,h,b,c,v=a[:,:5].T
  return (v>0)&(b>0)&(o>=b-1e-6)&(c>=b-1e-6)&(h>=o-1e-6)&(h>=c-1e-6)
 ok=geo(raw)&geo(ft)&(y['close'][:,j]>0)&(y['volume'][:,j]>0)&(d<='2026-11-02')
 same=(np.abs(ft[:,[0,3]]-raw[:,[0,3]])<=.0052).all(1)
 match=ok&same
 left=np.flatnonzero(match[:i]);right=np.flatnonzero(match[i:])+i
 distL=i-left[-1] if len(left) else None;distR=right[0]-i if len(right) else None
 if k.symbol=='6AQQ.DE':why='frazionamento e arrotondamento'
 elif not geo(ft)[i]:why='geometria'
 elif match.sum()<10:why='meno di 10 riscontri'
 elif not distL or not distR or max(distL,distR)>10:why='riscontro fuori finestra'
 else:
  a,b=left[-1],right[0];scale=y['close'][a,j]/raw[a,3]/(y['close'][b,j]/raw[b,3])
  if abs(scale-1)>1.e-6:why='scala variabile'
  elif ((np.nan_to_num(raw[a+1:b+1,5])!=0)|(np.nan_to_num(raw[a+1:b+1,6],nan=1)!=1)).any():why='evento'
  elif raw[i,4]>0 and (not same[i] or ft[i,4]!=raw[i,4]):why='disaccordo'
  elif k.data<cat.at[k.symbol,'listing_first_date']:why='prima quotazione'
  elif not (.65<ft[i,3]/raw[a,3]<1.5 and .65<ft[i,3]/raw[b,3]<1.5):why='salto'
  else:why='esaminare'
 details.append([k.symbol,k.data,why,match.sum(),distL,distR])
q=pd.DataFrame(details,columns='simbolo giorno motivo riscontri prima dopo'.split());print(q.motivo.value_counts());q.to_csv(T/'vincoli.csv',index=False)
q.motivo.value_counts().rename('casi').to_csv(R/'vincoli.csv')
print('ultimo ZSG0',d[good[:,m.get_loc("IE00BNTVVR89")]][-1])
