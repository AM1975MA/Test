"""Ricontrolla i risultati di EQ13 sul catalogo TR in modalità prudente."""
from pathlib import Path
import numpy as np,pandas as pd
code=Path('eq13/conti.py').read_text()
code=code[:code.index("  if tag=='C' and name=='P':")]+" return pd.DataFrame(results)\n"
code=code.replace("for name in ['L','P']:","for name in ['P']:").replace("for j,b,s in np.ndindex(91,5,4):","for b,s in np.ndindex(5,4):\n    j=90")
code=code.replace("V=dict(np.load(T/(('CM' if label=='CR' else label)+'.npz')))","V=dict(np.load(T/('TR_'+('CM' if label=='CR' else label)+'.npz')))\n   for field in ('ids','mode','w','alert'): V[field]=V[field][None]")
code=code.replace("O=Path('eq13')","O=Path('tmp12')")
env=dict(__name__='prudente')
exec(code,env)
key=['variante','conto','modello','scenario']
d=pd.concat([env['run'](tag) for tag in 'AC']).set_index(key).sort_index()
ref=pd.read_csv('eq13/sintesi.csv').query("conto=='P'").set_index(key).sort_index()
assert len(d)==len(ref)==88 and d.index.equals(ref.index)
for x in ['cagr','dd','sharpe','ordini','stop','finale','costi']:
 np.testing.assert_allclose(d[x],ref[x],rtol=1e-9,atol=1e-9)
d.to_csv('eq13t/prudente_TR.csv',float_format='%.12g')
print('TR P verificato, 88 scenari e controlli')
