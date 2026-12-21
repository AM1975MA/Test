"""Esclude tutte le barre aggiunte da D2. Fissa le identità della coppia per separare la sensibilità di conto."""
from finish import *
import prices as px
from unittest.mock import patch
from prova import rettifiche
def rebuild():
 setup()
 params=pd.read_csv(px.ET12/'results/D2_parametri.csv',parse_dates=['month'],float_precision='round_trip')
 params=params[params.model=='pre'].set_index(['month','feature'],verify_integrity=True)
 for m in ['EU','TR']:
  z=market(m);raw=rettifiche.carica(m,base=True)
  with patch.object(rettifiche,'carica',return_value=raw),np.load(px.DATA/f'{m}.npz') as ref,np.load(px.DATA/f'{m}_aux.npz') as aux:
   q=px.prices(m,ref,aux)
   px.trail(q);px.brake(q,params)
  print('Aperture rimosse',m,int(z.q['observed'].sum()-q['observed'].sum()),flush=True)
  for key in ('O','L','C','PC','observed','low_observed','gap','dist','width','recover'):
   z.q[key][:]=q[key]
  z.book=Broker(z.q,z.q['bm'].item())
  assert np.shares_memory(z.book._buffers[5],z.q['risk_mode'])
def compare():
 rebuild();loadpred('train','valid')
 rec=json.loads((OUT/'ricette.json').read_text())
 test={k:Recipe(**rec[k]) for k in [*STRAT,'MAIN','EXTRA','MAX900','M_no_shock']}
 if (OUT/'post.json').exists():test['POST']=Recipe(**json.loads((OUT/'post.json').read_text())['spec'])
 # Per le versioni con C il flag resta quello originale per isolare l'effetto sul conto.
 df=tag(evaluate(TRAIN+VALID,test,True)).drop(columns=MONTH)
 old=pd.read_csv(OUT/'conti.csv.gz')
 if 'POST' in test:old=pd.concat([old,pd.read_csv(OUT/'post_conti.csv.gz')[old.columns]],ignore_index=True)
 j=df.merge(old,on=['market','r','name','scenario'],suffixes=('','_orig'),validate='1:1')
 j['delta']=j.cagr-j.cagr_orig
 assert j[j.market=='USA'].delta.abs().max()<1.e-10
 write(j,'senza_innesti_conti.csv.gz')
 lines=[]
 for mk in [*M,'ALL']:
  g=j if mk=='ALL' else j[j.market.eq(mk)]
  for (n,s),x in g.groupby(['name','scenario']):
   lines.append([mk,n,s,len(x),x.cagr_orig.median(),x.cagr.median(),x.cagr.median()-x.cagr_orig.median(),x.delta.median(),(x.delta.abs()>1e-10).sum(),x.delta.min(),x.delta.max(),x.dd.quantile(.9)])
 h=pd.DataFrame(lines,columns='market name scenario n original med diffMedians medDelta changed minDelta maxDelta dd90'.split())
 write(h,'senza_innesti.csv');print(h[(h.market=='ALL')&(h.scenario=='base')].round(5).to_string(index=False))
if __name__=='__main__':compare()
