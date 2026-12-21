"""Verifica dell'archivio privato e ricalcolo dei risultati dai livelli giornalieri."""
from base183 import *
def main():
 if (U/'SHA256SUMS').exists():
  for line in (U/'SHA256SUMS').read_text().splitlines():
   sha,rel=line.split('  ',1)
   with (U/rel).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,rel
  print('Impronte del pacchetto verificate.')
 assert hashlib.sha256((O/'congelato.csv').read_bytes()).hexdigest()==(O/'sigillo.txt').read_text().strip()
 cut=pd.read_csv(O/'taglio_temporale.csv')
 assert len(cut)==126 and (cut.k==cut.atteso).all() and (cut.fine_dati<cut.applicazione).all()
 assert len(g)==1196 and (g.fx_date<g.date).all()
 v=pd.read_csv(U/'eurusd.csv',parse_dates=['date'])
 assert np.all(v.iloc[v.date.searchsorted(g.date)-1].usd_per_eur.to_numpy()==FX)
 for n in ('scelta','verifica','tutti'):
  scores=pd.read_csv(O/f'griglia_{n}.csv.gz')
  assert len(scores)==108192 and not scores.duplicated(['rule','k']).any()
  assert np.max(abs(scores[M].sum(1)-100))<1e-8
 ref=pd.concat([pd.read_csv(O/(k+'.csv')) for k in ['statiche','temporali']]).set_index(['regola','scelta','campione'])
 plans=pd.read_csv(O/'congelato.csv');cnt=0;err=0
 with np.load(U/'indici.npz') as z:
  assert set(z.files)==set(RULES)
  for n in RULES:
   p=z[n];assert p.shape==(300,3,len(DATES)) and np.isfinite(p).all()
   p[:,0]/=FX
   tests=[('libera',lookup(plans,n,100,3)[1],0),('lim25',lookup(plans,n,25,3)[1],0),('minima',lookup(plans,n,0,3)[1],0),('terzi',THIRDS,0),('WF25',wf(plans,n,25),24),('WFmax',wf(plans,n,100),24)]
   for label,j,a in tests:
    c,d=path(p,j,a)
    for k,i in IDX.items():
     h=ref.loc[(n,label,k)];m=stats(c[i],d[i])
     err=max(err,max(abs(h[q]-m[q]) for q in m))
     cnt+=1
 assert err<1.e-10
 print('Verificati 108192 codici, 126 decisioni temporali e',cnt,'riepiloghi. Scarto massimo',err)
if __name__=='__main__':main()
