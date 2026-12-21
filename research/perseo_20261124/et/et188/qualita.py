"""Esame descrittivo indipendente dalla modifica dei pesi. Dati individuali privati ET188."""
from pathlib import Path
import numpy as np,pandas as pd
h=Path(__file__).resolve().parent
def run():
 rows=[]
 for m in ['TR','USA','EU']:
  z=np.load(h.parent/f'tmp188/segnali_{m}.npz')
  z=dict(z)
  final=np.flatnonzero(z['grant'])
  assert (final>=0).all()
  for phase,rs in [('verifica',np.where(np.arange(300)%100>=70)[0]+1),('catalogo',np.array([0]))]:
   for i,key in enumerate(z['names']):
    j=1 if key in ['A10','B10','S10','S11','R2','R3','DIN','DIRETTO'] else 2 if key in ['A00','S00'] else 0
    act=z['side'][j][np.ix_(rs,final)];truth=z['real'][j][np.ix_(rs,final)];pp=z['op'][j][np.ix_(rs,final)]
    ret=z['ret'][i][np.ix_(rs,final)]
    p=z['pred'][i][np.ix_(rs,final)];fall=ret[:,:,0]<=-.03;per=fall&(ret[:,:,1]<=-.03)
    aa=z['alarm'][i][np.ix_(rs,final)]
    o=(truth==1).any(2);grant=(act>0)
    ok=np.isfinite(truth+pp).all(2);hit=grant&(np.where(act==1,truth[:,:,0],truth[:,:,1])==1)
    def ratio(a,b):return a/b if b else np.nan
    for kind,mask,av,benefit,target in [('O',ok,grant,hit,o),('P',np.isfinite(p).all(2)&np.isfinite(ret).all(2),aa,per&aa,per)]:
     a=av&mask;n=a.sum()
     rows.append([phase,m,key,kind,len(rs),len(final),mask.sum(),n,a.any(0).sum(),(target&mask).sum(),(benefit&mask).sum(),ratio((benefit&mask).sum(),n),ratio((benefit&mask).sum(),(target&mask).sum()),ratio((target&mask).sum(),mask.sum())])
 d=pd.DataFrame(rows,columns='fase area strategia avviso conti date valutabili segnali dateDistinte eventi eventiPresi precisione copertura frequenza'.split())
 d.to_csv(h/'out/qualita.csv',index=False,float_format='%.13g')
if __name__=='__main__':run()
