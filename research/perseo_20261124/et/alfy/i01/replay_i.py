"""G2 reconstruction in an isolated output directory. Original files are read-only."""
from core_i import *
import sys,shutil,gc
root=Path.cwd().resolve()
O=root/'cache'/'rebuild'
O.mkdir(exist_ok=True)
sys.path[:0]=[str(root/d) for d in ['../g01','../f01','..','../b01','../d01']]
os.environ.setdefault('ARCHIVE_DIR',str(root/'../../inputs/ETF'))
os.chdir(root/'../g01')
import panel_g as pg
import build_f as builder
import evaluate_f as model
from noise_g import green
from src.features import roll
def table(m,name):
 return f'{m}_{name}.parquet'
def run(us):
 ready();green()
 assert pg.audit(not us)>0
 for k in ['db.parquet','xeta_mask.npz']:
  if not us:
   shutil.copyfile(G/'private'/k,O/k)
 pg.P=O
 p=pg.add_features(pg.load(us))
 pg.P=Path('private')
 banned=p['ids'].isin(['FRAK','BTF','WBND','FFR']) if us else np.zeros(len(p['ids']),bool)
 if us:assert banned.sum()==4
 for k in ['ready','stress']:
  p[k]&=(p['adv']>=1e6)&(p['check_adv']>=1e6)
  p[k][:,banned]=False
 assert not (p['stress']&~p['ready']).any()
 d=p['d'];ids=p['ids']
 for k in ['open','high','low','close','volume','adv','check_adv','ret','div','valid','clean','kill','bad','ready','stress']:
  assert p[k].shape==(len(d),len(ids))
 # Keep only fields needed in the subsequent rolling risk and timing audit.
 prefix='USA' if us else 'EU'
 np.savez(O/(prefix+'_daily.npz'),dates=d.to_numpy(),names=ids.to_numpy().astype(str),
          **{k:p[k] for k in ['open','close','high','low','ret','adv','div','bad','valid','ready','stress','volume','clean']})
 for m in (['USA'] if us else ['TR','EU']):
  builder.P=O
  builder.make(p,m)
  old=Path('private/1000000')
  out=[]
  for field in ['features','members','outcomes']:
   name=table(m,field)
   x=sha(O/name);y=sha(old/name) if (old/name).is_file() else None
   if y and x!=y:pd.testing.assert_frame_equal(pd.read_parquet(O/name),pd.read_parquet(old/name),check_exact=False,atol=1.e-10,rtol=1.e-10)
   if field=='outcomes':assert x==sha(G/'private/1000000'/name)
   out.append([m,field,x,y,x==y,True])
  if us:
   model.P=O
   log=[];scores=[];miss=[]
   model.runs(m,log,miss,scores)
   folds=pd.DataFrame(log)
   assert ((folds.max_label+folds.H)<folds.first_test).all()
   folds.to_csv(R/'refit_folds.csv',index=False)
   frozen=pd.read_parquet(G/'private/1000000/USA_validation.parquet')
   for v in V:
    for h in (5,21):
     field=f'{v}_{h}_scores'
     name=table(m,field)
     a=pd.read_parquet(O/name)
     x=sha(O/name);y=sha(old/name) if (old/name).is_file() else None
     b=frozen[(frozen['view']==v)&(frozen.H==h)]
     assert np.array_equal(a.sid,b.sid) and np.array_equal(a.asset.astype(str),b.asset.astype(str))
     np.testing.assert_allclose(a[['mom63','mix_resid','fwd']],b[['mom63','mix_resid','fwd']],atol=1e-10,equal_nan=True)
     if y:pd.testing.assert_frame_equal(a,pd.read_parquet(old/name),check_exact=False,atol=1.e-10,rtol=1.e-10)
     out.append([m,field,x,y,x==y,True])
  pd.DataFrame(out,columns=['market','table','sha256','old_sha256','identical','verified']).to_csv(R/(m+'_replay.csv'),index=False)
  print('verified',m,len(out),flush=True)
if __name__=='__main__':run(sys.argv[1]=='USA')
