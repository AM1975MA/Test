from minute_meta import *
import concurrent.futures as cf
def run():
 t=metadata()
 u=set(pd.read_parquet(Path(os.environ.get('G2','/tmp/validate_g'))/'private/1000000/USA_validation.parquet',columns=['asset']).asset)
 blocks=[];js=[]
 for j in range(t.num_row_groups):
  g=t.row_group(j)
  lo,hi=g.column(8).statistics.min,g.column(8).statistics.max
  if lo not in u and hi not in u:continue
  if str(g.column(7).statistics.max)<'2020-12-01':continue
  first=min(x for x in [g.column(0).dictionary_page_offset,g.column(0).data_page_offset] if x is not None)
  c=g.column(g.num_columns-1)
  last=min(x for x in [c.dictionary_page_offset,c.data_page_offset] if x is not None)+c.total_compressed_size-1
  if blocks and first-blocks[-1][1]<500 and last-blocks[-1][0]<17000000:blocks[-1][1]=last
  else:blocks.append([first,last])
  js.append(j)
 print('blocks',len(blocks),len(js),sum(b-a+1 for a,b in blocks),flush=True)
 sparse=Path('cache/hf_sparse')
 with open(sparse,'wb') as f:
  f.write(b'PAR1');f.seek(size-4408357);f.write(Path('cache/footer').read_bytes()[-4408357:])
 def pull(r):
  start,end=r
  b=Path('cache')/('range'+str(start))
  if not b.exists():b.write_bytes(fetch(start,end))
  d=b.read_bytes();assert len(d)==end-start+1
  with open(sparse,'r+b') as out:
   out.seek(start);out.write(d)
  return [start,end,hashlib.sha256(d).hexdigest()]
 with cf.ThreadPoolExecutor(5) as pool:
  rows=list(pool.map(pull,blocks))
 pd.DataFrame(rows,columns=['start','end','sha256']).to_csv('results/minute_ranges.csv',index=False)
 p=pq.ParquetFile(sparse)
 frames=[]
 for k in range(0,len(js),8):
  q=p.read_row_groups(js[k:k+8],columns=['timestamp','ticker','open','close','volume','name']).to_pandas()
  stamp=q.timestamp.dt.tz_convert('America/New_York')
  times=stamp.dt.hour*100+stamp.dt.minute
  ok=q.ticker.isin(u)&times.isin([930,1530,1559])&stamp.dt.year.ge(2020)
  a=q[ok].copy();a['time']=times[ok];a['date']=stamp[ok].dt.tz_localize(None).dt.normalize().astype('datetime64[ns]')
  frames.append(a)
 x=pd.concat(frames,ignore_index=True);print(x.groupby('ticker').size(),flush=True)
 x.to_parquet('private/usa_minute.parquet',index=False)
 sparse.unlink()
if __name__=='__main__':run()
