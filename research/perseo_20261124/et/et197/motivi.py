"""Diagnosi descrittiva delle esclusioni, senza variare soglie o stime."""
from analisi import *
import sys
sys.path.insert(0,'et196')
from paniere import affidabili
a=np.load(T/'coppie_TR_0.npz');x=np.load('tmp196/volumi.npz');days=pd.DatetimeIndex(x['dates']);vals=x['valori']
d=pd.DatetimeIndex(np.load('tmp/prices_TR.npz')['dates'][a['ix'][-43:]])
q=a['D'][:,-43:,:2].astype(int)
r=[];mo=[]
for i,stamp in enumerate(d):
 t=pd.DatetimeIndex(z['dates']).searchsorted(stamp,side='right')-1
 p=vals[:days.searchsorted(z['dates'][t])];p=p[affidabili(p)][-60:]
 history=((p>0).sum(0)>=54)&((p[-20:]>0).sum(0)>=18)&(p[-1]>0)
 assert np.array_equal(history&(v[t]>=150000),M[1,t])
 for j in q[0,i]:
  reason='copertura' if not history[j] else 'volume' if not M[1,t,j] else 'duplicato' if not M[3,t,j] else 'resta'
  r.append([stamp.date(),str(stamp)[:7],x['codici'][j],sect[j],reason,v[t,j],fam[j] in fam[q[3,i]],fam[j] in fam[M[3,t]]])
a=pd.DataFrame(r,columns='data mese isin gruppo causa mediana20 famigliaInCoppiaD famigliaInD'.split())
a.to_csv(T/'motivi.csv',index=False)
a.groupby('causa').agg(slot=('mese','size'),mediana20=('mediana20','median'),famigliaInCoppiaD=('famigliaInCoppiaD','sum'),famigliaInD=('famigliaInD','sum')).to_csv(O/'esclusioni.csv',float_format='%.12g')
p=pd.read_csv(O/'mesi.csv')
for name in names:
 u=p[p.modello==name].sort_values('relativoDsuA')
 y=np.log1p(u.relativoDsuA.to_numpy())
 mo.append([name,u.iloc[0].mese,*u.iloc[0][['A','D']],np.expm1(sum(y)),np.expm1(sum(y[1:])),np.expm1(sum(y[3:])),(y>0).sum()])
export('dipendenza','modello peggiore A D relativo senzaPeggiore senzaTrePeggiori mesiPositivi',mo)
