"""Verifica puntuale della soglia. Ritaglio fino alla seduta precedente."""
import pandas as pd,numpy as np
from pathlib import Path
from scipy.special import softmax
B=Path('W09');R=Path('rebuild');rows=[]
for version,params,grid in [('D2','param','grid_TRd2'),('storico_parametri_D2','param','grid_TRrisk'),('storico','senza/param','senza/grid_TRd2')]:
 p=pd.read_csv(R/(params+'.csv'),float_precision='round_trip').query("month=='2024-01-01'").set_index('feature')
 q=np.load(R/(grid+'.npz'))
 i=pd.DatetimeIndex(q['dates']).get_loc('2024-01-02')
 j=pd.Index(q['tickers']).get_loc('IE000XAGSCY5');h=pd.Index(q['tickers']).get_loc(q['bm'].item())
 cl=pd.DataFrame(q['close'][:,[j,h]],index=pd.DatetimeIndex(q['calendar'])).loc[:'2023-12-29']
 l=np.log(cl);s=l.diff().iloc[-63:,0].std()
 def slope(n):return np.polyfit(np.arange(n),l.iloc[-n:,0],1)[0]
 alert=float(cl.iloc[-1,1]/cl.iloc[-63:,1].max()<=.92 or cl.iloc[-1,1]/cl.iloc[-6,1]<=.95)
 x=np.array([np.log(s),alert,slope(5)/s,(slope(5)-slope(21))/s,(l.iloc[-1,0]-l.iloc[-63:,0].max())/s,l.diff().iloc[-10:,0].std()/s,l.iloc[-1,1]-l.iloc[-6,1],(l.iloc[-1,1]-l.iloc[-63:,1].max())])
 z=np.nan_to_num((x-p.center.values[1:])/p.scale.values[1:])
 a=softmax(np.r_[1,np.clip(z,-4,4)]@p[['down','flat','up']].values);score=a[0]-a[-1]
 d=.055 if alert or score>=.10 else np.clip(3*s,.055,.12)
 assert abs(q['dist'][i,j]-d)<1e-10
 rows.append([version,s,score,d])
print(rows)
pd.DataFrame(rows,columns='variante sigma punteggio distanza'.split()).to_csv(B/'soglia.csv',index=False)
