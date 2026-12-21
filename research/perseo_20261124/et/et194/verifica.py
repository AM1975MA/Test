from base import *
import sys
def get(file):return pd.read_csv(O/(file+'.csv'))
for f,n in [('esiti',144),('diretto',216),('finestre',432),('assoluto',144),('relativo',216),('potenza',54),('dipendenza',36),('insieme',12),('annuali_TR',276)]:
 x=get(f);assert len(x)==n and np.isfinite(x.select_dtypes('number')).all().all()
f=get('finestre');assert (f.vince+f.pari+f.perde==f.n).all()
r=get('relativo');assert np.allclose(r.sotto+r.pari+r.sopra,1)
a=get('assoluto');assert np.allclose(a.perdita+a.pari+a.utile,1)
assert get('audit').eseguiti.sum()==516178
# Ricostruzione alternativa dei tre contributi comuni sul catalogo TR
z,v,ix,d=load('TR')
tick=pd.read_csv(T/'sensibilita.csv').query("j==90 and area=='TR' and ref=='UNICA'").etf.values
ff=np.split(z['fills'],np.cumsum(z['sizes'])[:-1]);op=z['op'];u=z['used']
out=[]
for i in range(4):
 f=ff[360+i];w=v[90,i,0];t=ix[24];daily=np.diff(w)
 for code in tick:
  k=np.flatnonzero(z['tickers']==code).item();h=f[f['id']==u[k]]
  cash=np.bincount(h['day'],-h['fee']-h['qty']*h['price'],minlength=len(w)).cumsum()
  sh=np.bincount(h['day'],h['qty'],minlength=len(w)).cumsum()
  daily-=np.diff(np.r_[0,cash[:-1]+sh[:-1]*op[1:,k]])
 out.append(np.log1p(daily[t:]/w[t:-1]).sum())
for r in get('insieme').query("gruppo=='catalogo'").itertuples():
 assert abs(np.expm1(out[names.index(r.nome)]-out[names.index(r.ref)])-r.relativo)<2e-11
if len(sys.argv)>1:
 def rev(f):
  df=pd.read_csv(Path(sys.argv[1])/(f+'.csv')).rename(columns=dict(group='gruppo',months='mesi',window='k',strategy='nome',block='blocco'))
  return df.replace({'U':'UNICA','E':'E0013'})
 def check(f,ext,key,c1,c2):
  x=get(f).query("area=='TR'").set_index(key.split())
  y=rev(ext).set_index(key.split());idx=x.index.intersection(y.index)
  assert len(idx)>0
  err=np.abs(x.loc[idx,c1.split()].values-y.loc[idx,c2.split()].values).max()
  assert err<2e-10,(f,err)
  print(f,len(idx),err)
 check('esiti','summary','gruppo scenario mesi nome','cagr DD Sh So peggiore duePeggiori','CAGR DD Sharpe Sortino worst meanWorst2')
 check('finestre','rolling','gruppo scenario mesi k nome ref','vince pari perde minimo mediana massimoDD','win tie loss worst median maxDD')
 check('assoluto','blocks','gruppo scenario blocco nome','q05 es05 DD95 mediana','q05 avg500 DD95 median')
 check('relativo','pairs','gruppo scenario blocco nome ref','q05 es05 mediana','q05 avg500 median')
 check('potenza','power','nome blocco mesi','potenza minimo80','power alphaCorrectedMDE')
 check('dipendenza','neutral','gruppo nome ref','neutro vinceNeutro','medianIndividualMinReturn individualWins')
 for f,ext,col in [('assoluto','blocks','perdita'),('relativo','pairs','sotto')]:
  key=['gruppo','scenario','blocco','nome']+(['ref'] if ext=='pairs' else [])
  z=get(f).query("area=='TR'").merge(rev(ext),on=key)
  assert np.allclose(z[col],z.loss/z.n) and np.allclose(z.pari,z.tie/z.n)
print('ET194 OK')
