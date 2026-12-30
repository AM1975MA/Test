"""Post-freeze sensitivity for XESC. Primary data and signals never overwritten."""
from common_k import *
import extension_k as ext
from evaluate_k import evaluate
def compare():
 from prices_k import fetch
 z=pd.read_parquet('../d01/private/XETRA_research_D.parquet',filters=[('isin','==','LU0380865021')]).set_index('date')
 import urllib.request as req
 rows=[]
 assert fetch('XESC.DE')[-1]=='ok'
 for sym in ['XESC','XUKS']:
  path=C/(sym+'2019.json')
  if not path.exists():
   url=f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}.DE?period1=1546300800&period2=1793664000&interval=1d&events=div%2Csplits'
   with req.urlopen(req.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=45) as f:path.write_bytes(f.read())
  for label,f in [('history',path),('bridge',C/'bars'/(sym+'.DE.json'))]:
   d=json.loads(f.read_bytes())['chart']['result'][0]
   assert d['meta']['symbol']==sym+'.DE'
   v=pd.DataFrame(d['indicators']['quote'][0],index=pd.to_datetime(d['timestamp'],utc=True,unit='s').tz_convert('Europe/Berlin').tz_localize(None).normalize())
   a,b=v.align(z[v.columns],join='inner')
   diff=(a/b-1).abs().dropna()
   rows.append(dict(symbol=sym,test=label,n=len(diff),exact=int((diff.max(axis=1)<1.e-6).sum()),median_close_error=diff.close.median(),corr=a.close.pct_change(fill_method=None).corr(b.close.pct_change(fill_method=None)),sha=digest(f)))
 out=pd.DataFrame(rows);out.to_csv(R/'identity.csv',index=False)
 print(out.iloc[:,:6].to_string(index=False))
 assert out.iloc[1].exact==out.iloc[1].n and out.iloc[0]['corr']>.99
def run():
 ext.confirm();compare()
 ext.P=P/'xesc';ext.C=C/'xesc';ext.R=R/'xesc'
 for path in [ext.P,ext.C,ext.R]:path.mkdir(exist_ok=True)
 if not (ext.C/'bars').exists():(ext.C/'bars').symlink_to((C/'bars').resolve(),target_is_directory=True)
 a=pd.read_parquet(P/'cohort.parquet');k=a.asset=='LU0380865021'
 assert k.sum()==1 and a.loc[k,'symbol'].item()=='XUKS.DE'
 a.loc[k,'symbol']='XESC.DE';assert a.symbol.is_unique
 a.to_parquet(ext.P/'cohort.parquet',index=False)
 ext.extend('EU')
 assert pd.read_parquet(ext.P/'EU_source.parquet').state.eq('ok').all()
 for m in ['EU','TR']:ext.score(m)
 blocks=[pd.read_parquet(P/'USA_new.parquet')]
 for m in ['EU','TR']:
  ext.labels(m);blocks.append(pd.read_parquet(ext.P/f'{m}_new.parquet'))
 evaluate(pd.concat(blocks,ignore_index=True),'identity')
if __name__=='__main__':run()
