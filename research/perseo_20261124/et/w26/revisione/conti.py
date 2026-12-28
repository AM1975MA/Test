"""Verifica indipendente dell'identità economica e dei voti. Solo archivio locale della replica."""
from pathlib import Path
import numpy as np,pandas as pd
from collections import Counter
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=Path('W26/privato'); repo=Path(__file__).parent
A=pd.read_csv(P/'settori.csv.gz');G=A.g.unique()
cat=pd.read_csv('W25/privato/universo.csv',keep_default_na=False).merge(pd.read_csv('W19/privato/settori.csv',keep_default_na=False),validate='1:1')
assert len(cat)==2083 and cat.groupby(['market','family']).settore.nunique().max()==1
rows=[]
for m in ['TR','EU','USA']:
 tab=cat[cat.market==m].reset_index(drop=True)
 om=tab.indice.str.contains('^(?:msci|ftse) korea |gold miners|commodity producers gold').to_numpy()
 assert om.sum()==(11 if m=='TR' else 0)
 with np.load(f'rebuild/senza/grid_{m}d2.npz') as z:
  d=pd.DatetimeIndex(z['dates']);op=z['O'][:,:len(tab)];div=np.zeros_like(op)
  np.testing.assert_array_equal(tab.ticker,z['tickers'][:-2])
 if m=='TR':
  with np.load('conto_TR/barre.npz') as z:
   bar=z['raw'];div=np.nan_to_num(bar[:,:,5]);price=bar[:,:,0]
   op=pd.DataFrame(np.where((price>0)&(z['pc']>0),price,np.nan)).ffill().fillna(1).to_numpy()
 start=d.searchsorted('2024-01-01')
 assert str(d[-1].date())=='2026-11-02'
 for universe in ['base','KO']:
  nvote=ntie=naccount=ntrades=0
  errnav=errw=0.
  for g in G:
   with np.load(P/universe/f'{g}_{m}.npz') as ar:
    mask=tab[g].to_numpy() if g!='FULL' else np.ones(len(tab),bool)
    if universe=='KO':mask &= ~om
    np.testing.assert_array_equal(mask,ar['keep'])
    h=ar['h'][24:]
    np.testing.assert_array_equal(d[h].to_period('M').astype(str),pd.period_range('2024-01','2026-10',freq='M').astype(str))
    raw=ar['raw'];ids=ar['ids'];weights=ar['w'];alpha=ar['alpha'];sel=ar['D_ids'][h];W=ar['D_w'][h]
    for i,day in enumerate(h,24):
     assert day==np.where(d.to_period('M')==d[day].to_period('M'))[0][1]
     pairs=[tuple(sorted(a)) for a in raw[i]]
     count=Counter(pairs);v=Counter()
     for idx,p in enumerate(pairs):
      vote=1/(count[p]*len(count))
      assert abs(vote-alpha[i,idx])<1e-14
      for j,w in zip(ids[idx,i],weights[idx,i]):
       if w>0 and j<len(tab):v[j]+=vote*w
     # Si considera valida qualunque identità a parità di voto all'ultimo posto utile.
     held=sel[i-24][W[i-24]>0]
     assert len(held)==min(len(v),2)
     values=np.array([v[j] for j in held])
     order=sorted(v.values(),reverse=True)
     np.testing.assert_allclose(order[:2],values,atol=1e-14,rtol=0.)
     if len(v)>2 and abs(order[1]-order[2])<1e-14:ntie+=1
     if len(held):
      w=values*sum(v.values())/sum(values)
      errw=max(errw,max(abs(w-W[i-24,:len(held)])))
     nvote+=1
    for tag in [k[:-4] for k in ar.files if k.endswith('_ord')]:
     fills=ar[tag+'_ord'];ref=ar[tag]
     dt=fills['day'].astype(int);id0=fills['id'].astype(int);q=fills['qty'];px=fills['price'];st=fills['stop'].astype(bool)
     assert mask[id0].all() and (dt>=start).all() and (dt<len(d)-1).all() and (q==np.rint(q)).all()
     np.testing.assert_allclose(op[dt[~st],id0[~st]],px[~st],atol=1.e-10,rtol=0.)
     fee=1.+abs(q*px)*(.003 if tag.endswith('costi') else .0015)
     np.testing.assert_allclose(fee,fills['fee'],rtol=0,atol=1.e-10)
     # Flussi di cassa dell'ordine alla seduta successiva per NAV pre-ordini e quote detenute.
     cash=10000.-np.bincount(dt-start+1,q*px+fee,minlength=len(ref)).cumsum()
     assert np.min(cash)>=-1.e-7
     uniq,which=np.unique(id0,return_inverse=True)
     positions=np.zeros((len(ref),len(uniq))); np.add.at(positions,(dt-start+1,which),q)
     positions=np.cumsum(positions,axis=0);assert np.min(positions)>=0.
     nav=cash+(np.nan_to_num(op[start:,uniq])*positions).sum(axis=1)+(div[start:,uniq]*positions).sum(axis=1).cumsum()
     errnav=max(errnav,max(abs(ref-nav)));naccount+=1;ntrades+=len(q)
  assert errw<1e-12 and errnav<1e-6
  rows.append([m,universe,nvote,ntie,errw,naccount,ntrades,errnav]);print(rows[-1],flush=True)
out=pd.DataFrame(rows,columns='area universo voto pari_limite errore_pesi conti ordini errore_saldo'.split())
assert out.conti.sum()==1860
out.to_csv(repo/'verifica_conti.csv',index=False)
