"""Offline: recalculate every paired contrast and both cost validations from included panels."""
import common_k,spread_k,evaluate_k
from common_k import *
from tempfile import TemporaryDirectory
import shutil
def main():
 h=[l for l in Path('SHA256.txt').read_text().splitlines()] if Path('SHA256.txt').exists() else []
 for l in h:
  assert digest(l[66:])==l[:64],l[66:]
 with TemporaryDirectory() as name:
  base=Path(name)
  shutil.copyfile(R/'parent_manifest.txt',base/'SHA256.txt')
  common_k.J=base
  for mod in (spread_k,evaluate_k):mod.P=mod.R=base
  def panel(m,d=''):return pd.read_parquet(P/d/f'{m}_new.parquet')
  for tag in ['history','new','repaired','identity','corrected']:
   if tag=='history':x=pd.read_parquet(P/'history_input.parquet')
   else:
    eu=[pd.read_parquet(P/f'{m}_repaired.parquet') if tag=='repaired' else panel(m,'xesc' if tag in ['identity','corrected'] else '') for m in ['EU','TR']]
    x=pd.concat([panel('USA','epi' if tag=='corrected' else '')]+eu,ignore_index=True)
   evaluate_k.evaluate(x,tag)
   for k in ['contrast','metrics','ic','costs']:
    f=f'{tag}_{k}.csv'
    pd.testing.assert_frame_equal(pd.read_csv(base/f),pd.read_csv(R/f),atol=1.e-7,rtol=1.e-7)
  for pre,ms in [('',MARKETS),('fixed_',['TR','EU'])]:
   spread_k.estimate(pd.concat([pd.read_parquet(P/(pre+m+'_match.parquet')) for m in ms],ignore_index=True),pre)
   f=pre+'spread_test.csv'
   pd.testing.assert_frame_equal(pd.read_csv(base/f),pd.read_csv(R/f),atol=1.e-7,rtol=1.e-7)
 print('22 tables OK')
if __name__=='__main__':main()
