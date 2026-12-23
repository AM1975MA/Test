from pathlib import Path
import sys
sys.path.insert(0,'eq12')
a=Path('eq12/scelta.py').read_text()
exec(a.rsplit('if __name__',1)[0])
B=T/'rep14';B.mkdir(exist_ok=True);R=B
plans,ranks=parentsC()
for m in M:
 x=pd.read_csv(T/f'{m}_109.csv',index_col='date',parse_dates=['date','known'])
 p=plans[m];assert p.dropna(subset=['a']).index.equals(x.index)
 p.loc[x.index,['known','a','b']]=x[['known','a','b']]
exec(a[a.index(" fit=B/'fit'"):].replace(" fit=B/'fit'","if True:\n fit=B/'fit'").replace("if not fit.exists():","if True:"))
for m in M:
 for k in ('D','NO_CLUSTER'):
  n=f'plans_{m}_{k}.npz'
  z=np.load(B/n);ref=np.load('esecuzione/C/'+n)
  for col in ['ix','plan','mode']:
   np.testing.assert_array_equal(z[col],ref[col])
  print(m,k,'verificato')
