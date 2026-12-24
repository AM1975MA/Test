from pathlib import Path
import sys
sys.path.insert(0,'eq19')
import conto
conto.D=Path('tmp19d');conto.R=Path('eq19d')
exec(Path('eq19/conto_audit.py').read_text())
for file,fields in [('conto',['cagr','dd','ordini','finale','costi','cassa','sharpe','sortino']),('conto_mesi',None)]:
 v=pd.read_csv('eq19d/'+file+'.csv.gz').query("strategia in ['R149','U109']").set_index(cols_key).sort_index()
 z=pd.read_csv('eq19c/'+file+'.csv.gz').loc[lambda t:t.strategia.isin(['R149','U109'])].set_index(cols_key).sort_index()
 assert v.index.equals(z.index) and len(v)==1820
 if fields is None:fields=v.columns
 np.testing.assert_allclose(v[fields],z[fields],atol=1e-8,rtol=0)
print('Replica OK')
