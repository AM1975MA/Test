from checks import *
import tempfile,shutil,subprocess,sys
def run():
 green()
 with tempfile.TemporaryDirectory() as root:
  d=Path(root)
  for pattern in ('*.py','*.md'):
   for x in Path('.').glob(pattern):shutil.copy2(x,d/x)
  shutil.copytree(R,d/R)
  (d/P).mkdir()
  for f in ('labels','proposals','payments','extra_alerts'):
   x=P/(f+'.parquet');shutil.copy2(x,d/x)
  names=['folds','Alfy_01L','contrasts','details','timing','years','diagnostic','attribution','audit','subperiods','spread_floor','events','influence','ic_common']
  for f in names:(d/R/(f+'.csv')).unlink()
  for script in ('models','evaluate','diagnose','audit','eventcheck','influence'):
   subprocess.run([sys.executable,script+'.py'],cwd=d,check=True)
  for f in names:
   x=R/(f+'.csv')
   pd.testing.assert_frame_equal(pd.read_csv(x),pd.read_csv(d/x),rtol=1.e-7,atol=1.e-7)
  a=P/'predictions.parquet'
  pd.testing.assert_frame_equal(pd.read_parquet(a),pd.read_parquet(d/a),rtol=1.e-8,atol=1.e-8)
  assert json.loads((R/'gate01L.json').read_text())==json.loads((d/R/'gate01L.json').read_text())
  print(len(names),'tables OK, predictions OK, gate OK')
if __name__=='__main__':run()
