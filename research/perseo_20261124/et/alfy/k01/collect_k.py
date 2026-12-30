"""One opening window per call, isolated from the frozen study. Run after dissemination."""
from datetime import datetime,date
from zoneinfo import ZoneInfo
from pathlib import Path
import pandas as pd,numpy as np,subprocess,os,shutil,argparse,hashlib
import retrieve_eu,euro_k
def main(day,root,ids,us,exe):
 day=date.fromisoformat(day).isoformat()
 run=(root/day/('EU' if us is None else 'USA')).resolve()
 if (run/'DONE').exists():return
 for d in ['private','cache','results']:(run/d).mkdir(parents=True,exist_ok=True)
 a=pd.read_parquet(ids,columns=['market','asset'])
 assert not a.duplicated().any()
 if us is None:
  a.to_parquet(run/'private/cohort.parquet',index=False)
  wd=os.getcwd()
  try:
   os.chdir(run)
   retrieve_eu.run([day])
   f=pd.read_csv('results/eu_sources.csv')
   if len(f)!=12 or not f.valid.all():raise RuntimeError('missing quote minute')
   euro_k.run(live=True)
   w=pd.read_parquet('cache/eu.parquet')
  finally:os.chdir(wd)
 else:
  rows=[];log=[]
  ref=us/('EQY_US_ALL_REF_MASTER_'+day.replace('-','')+'.gz')
  master=pd.read_csv(ref,sep='|',encoding='latin-1',dtype=str,keep_default_na=False)
  ok=master.loc[master.Security_Type.eq('ETF')&master.Test_Symbol_Flag.eq('N'),'Symbol']
  with ref.open('rb') as stream:log.append([ref.name,hashlib.file_digest(stream,'sha256').hexdigest()])
  eligible=a.loc[a.market.eq('USA')&a.asset.isin(ok),'asset']
  for venue in ['ARCA','TEXAS']:
   index=sorted(us.glob(f'EQY_US_TAQ_{venue}_BBO_*_{day.replace("-","")}.gz'))
   if len(index)!={'ARCA':2,'TEXAS':6}[venue]:raise RuntimeError('check channel count for '+venue)
   for file in index:
    path=run/'cache'/(file.name+'.csv')
    with path.open('w') as stream:subprocess.run([str(exe.resolve()),str(file.resolve())],stdout=stream,check=True)
    with file.open('rb') as stream:log.append([file.name,hashlib.file_digest(stream,'sha256').hexdigest()])
    cols='slot msg seq stamp asset symseq ask aq bid bq cond flag'.split()
    q=pd.read_csv(path,names=cols,keep_default_na=False)
    q['lag']=(pd.to_timedelta(q.slot)-pd.to_timedelta(q.stamp)).dt.total_seconds()
    q=q[q.cond.eq('R')&q.lag.between(0,60)&q.stamp.str[:8].ge('09:30:00')&q.asset.isin(eligible)].copy()
    rows.append(q.assign(day=day,venue=venue))
  w=pd.concat(rows,ignore_index=True)
  pd.DataFrame(log,columns=['file','sha256']).to_csv(run/'results/us_sources.csv',index=False)
 w=w[(w.ask>w.bid)&(w.bid>0)&(w.bq>0)&(w.aq>0)].copy()
 assert not w.duplicated(['venue','asset','slot']).any() and len(w)>0 and w.day.eq(day).all()
 w['spread']=20000*(w.ask-w.bid)/(w.ask+w.bid)
 w['depth']=(w.bid*w.bq>=1000)&(w.ask*w.aq>=1000)
 w[['asset','day','slot','venue','lag','depth','spread']].to_parquet(run/'private/observed.parquet',index=False)
 w.groupby(['day','slot','venue']).agg(n=('asset','size'),median=('spread','median'),depth=('depth','sum')).to_csv(run/'results/opening.csv')
 (run/'DONE').write_text('observation only, no execution or calibration\n')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--day',default=datetime.now(ZoneInfo('Europe/Berlin')).date().isoformat())
 p.add_argument('--root',type=Path,default=Path('collection'))
 p.add_argument('--ids',type=Path,default=Path('private/cohort.parquet'))
 p.add_argument('--us',type=Path)
 p.add_argument('--exe',type=Path,default=Path('cache/book'))
 main(**vars(p.parse_args()))
