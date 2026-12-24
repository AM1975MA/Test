"""Usare nella work EQ19B ricostruita. Nessun addestramento."""
import numpy as np,pandas as pd,sys,hashlib
from pathlib import Path
C=Path("eq19c"); D=Path("tmp19c"); D.mkdir(exist_ok=True)
inputs = ['tmp19/dettaglio.csv.gz','tmp19/pairs.npz','tmp19/rank.csv','eq19b/gambe.csv','eq19b/mesi.csv','eq19/conto.csv.gz','eq19/conto_mesi.csv.gz','tmp17/barre.npz','tmp12/prices_TR.npz','tmp12/test_CM.npz','esecuzione/C/piani.npz','esecuzione/C/segnali.npz','eq11/motore.cpp','eq13/conti.py','eq19/conto.py','eq19/conto_audit.py','eq19/stat.py','et193/broker.py']
(C/'input.sha256').write_text(''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in inputs))
p=np.load('tmp19/pairs.npz')
cat=pd.Index(np.load('tmp12/prices_TR.npz')['tickers'][:1848])
v=pd.read_csv('tmp19/dettaglio.csv.gz').query("metodo=='R149'").sort_values(['j','mese']).reset_index(drop=True)
assert len(v)==91*82 and not v.duplicated(['j','mese']).any() and not v.cambia_dopo.any()
assert (v.mese.values.reshape(91,82)==pd.period_range('2020-01',periods=82,freq='M').astype(str).to_numpy()).all()
def assignment(names):
 d=sorted(set(t for t in names if pd.notna(t)))
 return d+['CASSA']*(2-len(d))
cash=np.array([assignment(t) for t in v[['eq1','eq2']].values])
assert np.array_equal(cash,[assignment(t[::-1]) for t in v[['eq1','eq2']].values])
assert ((cash!='CASSA').sum(1)==v.n).all()
assert np.all([set(a)-{'CASSA'}<=set(b) for a,b in zip(cash,v[['tr1','tr2']].values)])
v[['C1','C2']]=cash
direct=cat.append(pd.Index(['CASSA'])).get_indexer(cash.ravel()).reshape(91,82,2)
assert (direct>=0).all()
np.testing.assert_equal(cat.get_indexer(v[['tr1','tr2']].values.ravel()).reshape(91,82,2),p['R149'])
w=v.n.values.reshape(91,82)==2
np.testing.assert_equal(p['R149'][w],direct[w])
v.to_csv(D/'scelte.csv.gz',index=False,compression={'method':'gzip','mtime':0})
np.savez(D/'pairs.npz',U109=p['U109'],R149=p['R149'],CASSA=direct)
src=Path('eq19/conto.py').read_text().replace("Path('eq19')","Path('eq19c')").replace("'tmp19","'tmp19c")
src=src.replace('    return code', '''    return code.replace(";q['dist']=np.load(T/tag/'dist_TR.npy')","")''')
exec(src,{'__name__':'__main__'})
