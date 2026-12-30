import os,struct,io,urllib.request,pyarrow.parquet as pq,numpy as np,pandas as pd,hashlib,time
from pathlib import Path
url='https://huggingface.co/datasets/CryptoSpartan/stocks_bars_1m/resolve/main/stocks_bars_1m.parquet'
size=10927267185
def fetch(begin,end):
 for t in range(3):
  try:
   req=urllib.request.Request(url,headers={'Range':f'bytes={begin}-{end}'})
   with urllib.request.urlopen(req,timeout=80) as f:
    assert f.status==206 and f.headers.get('content-range')==f'bytes {begin}-{end}/{size}',f.headers.get('content-range')
    data=f.read(end-begin+2);assert len(data)==end-begin+1;return data
  except Exception as e:
   if t==2:raise
   time.sleep(2**t)
def metadata():
 f=Path('cache/footer')
 if not f.exists():f.write_bytes(fetch(size-4408349-8,size-1))
 data=f.read_bytes()[-4408357:];assert len(data)==struct.unpack('<I',data[-8:-4])[0]+8
 return pq.read_metadata(io.BytesIO(b'PAR1'+data))
if __name__=='__main__':
 t=metadata()
 print(t,t.schema)
 for j in [0,1,100,t.num_row_groups-1]:
  g=t.row_group(j);print(j,g.num_rows,[(g.column(i).path_in_schema,str(g.column(i).statistics.min),str(g.column(i).statistics.max),g.column(i).total_compressed_size) for i in range(g.num_columns) if g.column(i).statistics])
