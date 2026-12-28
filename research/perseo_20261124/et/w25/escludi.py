"""W25B. Deriva in modo verificabile i programmi dall'implementazione della replica."""
from pathlib import Path
import sys
which=sys.argv[1]
assert which in ['K','O','KO']
dest='W25/privato/'+which
Path(dest).mkdir(exist_ok=True)
mask="""
import pandas as pd
cat25=pd.read_csv(root/'W17/privato/universo.csv',keep_default_na=False).query("market=='TR'")
k25=cat25.indice.str.contains("^(?:msci|ftse) korea ")
o25=cat25.indice.str.contains('gold miners|commodity producers gold')
assert k25.sum()==4 and o25.sum()==7
drop25={'K':k25,'O':o25,'KO':k25|o25}['WHICH']
dropped25=cat25.loc[drop25,'ticker'].values
""".replace('WHICH',which)
if sys.argv[2]=='fit':
 s=Path('W25/fit.py').read_text().replace('W25/privato',dest).replace('    local=panel.loc[mask]',"    local=panel.loc[mask & ~((panel.market=='TR') & panel.ticker.isin(dropped25))]").replace("if g=='FULL':","if False:").replace('def estimate(g):',mask+'\ndef estimate(g):')
else:
 s=Path('W25/test.py').read_text().replace('W25/privato',dest)
 s=s[:s.index('  with np.load(w.dest')]+s[s.index(' model.choices='):]
 s=s.replace(' model.choices=',""" for m in M:
  if m=='TR':
   keep=U[f'{g}_{m}_B'] & ~drop25.values
   U[f'{g}_{m}_B']=keep
   b=A.P.H[m];new=A.P.ridge(b,keep)
   for k,(v,wgt) in A.P.histplan(b,keep).items():new[k]=v;new[k+'_mode']=wgt
   pp[m]=new
  else:
   with np.load(root/'W25/privato'/f'plan_{g}_{m}.npz') as ar:pp[m]={k:ar[k] for k in ar}
 model.choices=""")
 s=s.replace('def job(g):',mask+'\ndef job(g):').replace(' valid={} ', ' valid={} ')
 s=s.replace(' valid={}\n',""" A.P.fc=A.P.sel.load_fc();A.P.H={'TR':A.P.hist('TR')}
 valid={}
""")
 s=s[:s.index(' np.testing.assert_allclose(pred,np.load')]+s[s.index(' for k in range(pd.Period'):]
 s=s[:s.index('  plans=dict(')]+"""  plans=dict(R=R,D=D,XB=XB)
  data=dict(dates=d.values,mo=mo[48:83]-start,start=start,scala=sx[test])
  if True:
"""+s[s.index('   for key,plan in plans.items():'):]
 s=s[:s.index('    if key in')]+"""    for sc in ['base','ritardo']:
"""+s[s.index("     tag=key+'_'+sc;"):]
 s=s[:s.index("     if key in ['D'")]+s[s.index('     data[tag]=v;'):]
 s=s.replace("  np.savez_compressed(dest/f'conti_", "  if m=='TR':assert not np.isin(ids[start:en],np.flatnonzero(drop25)).any()\n  np.savez_compressed(dest/f'conti_")
 s=s.replace("     assert keep[f['id']].all()", "     assert keep[f['id']].all()\n     if m=='TR':assert not drop25.values[f['id']].any()")
Path(dest,sys.argv[2]+'.py').write_text(s)
exec(compile(s,'w25b_'+sys.argv[2]+'.py','exec'))
