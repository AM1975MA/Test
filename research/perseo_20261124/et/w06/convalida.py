from pathlib import Path
import pandas as pd,numpy as np
P=Path('W06')
M=['TR','USA','EU']
out=[]
for m in M:
 def read(f):return pd.read_csv(P/f'{m}_{f}.csv')
 f=read('fit');a=read('controlli');c=read('scelte');t=read('tagli')
 counts=a.groupby('tipo').n.sum()
 assert not t.scarti.any() and len(t)==495
 assert len(c)==575 and (c.fine<c.decisione).all()
 assert not c.duplicated(['regola','decisione']).any()
 assert (f.ultimo_target<f.ultimo).all() and (f.ultimo<f.esecuzione).all()
 assert f.distanza.min()>=5 and c.distanza.min()>=5
 z=np.load(P/f'{m}_nav.npz')
 o=np.load(P/f'{m}_ordini.npz')
 assert len(o.files)==190 and len(z.files)==192
 d=pd.DatetimeIndex(z['date'])
 for k in o.files:
  assert (z[k]>0).all() and np.isfinite(z[k]).all()
  if k.startswith(('L_','A_','R_')):
   assert (z[k][:z['mo'][27]+1]==10000).all()
   assert (o[k]['day']>=z['mo'][27]+1).all()
 assert d[z['mo'][27]]==pd.Timestamp('2022-04-01') and d[-1]==pd.Timestamp('2026-11-02')
 overlap=read('coppie').comuni
 assert len(overlap)==55 and overlap.max()<2
 out.append([m,len(f),f.distanza.min(),len(c),c.distanza.min(),counts.interno,counts.esterno,len(t),sum(overlap==0)])
x=pd.DataFrame(out,columns='area date_fit gap_fit scelte gap_scelta interni esterni oscuramenti nessun_nome'.split())
assert x.interni.sum()==8880 and x.esterni.sum()==3564
print(x.to_string(index=False))
x.to_csv(P/'controlli.csv',index=False)
e=pd.read_csv(P/'replica.csv').query('mesi==58')
assert len(e)==96 and e.ordini_interi.sum()==43400
assert pd.read_csv(P/'origine.csv').righe.sum()==177120
assert len(pd.read_csv(P/'fit_stop.csv'))==169
b=pd.read_csv(P/'bande.csv')
assert len(b)==288 and b.query('blocco==6').attivo.sum()==79
assert not ((b.blocco.isin([6,12])) & b.attivo & ((b.inf>0)|(b.sup<0))).any()
print('W06 controlli OK')
