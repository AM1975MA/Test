"""Retrieve only submission and fund-level data from the public quarterly archives."""
import urllib.request,zipfile,io,json,hashlib,time,struct,zlib,gzip,re
from pathlib import Path
C=Path('cache/nport');C.mkdir(parents=True,exist_ok=True)
URL='https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets'
def load(url,header):
 for attempt in range(3):
  time.sleep(.45+attempt*1.5)
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ETF research project, fund data analysis','Accept-Encoding':'identity',**header}),timeout=35) as r:
    assert r.status in (200,206)
    if header:assert r.status==206,r.status
    return r.read(),r.headers
  except Exception as e:
   if attempt==2:raise
def run():
 x,h=load(URL,{})
 files=re.findall('href="([^"]+nport[^"]*?zip)"',x.decode())
 print('quarters',len(files),flush=True)
 for f in files:
  url='https://www.sec.gov'+f;key=f.split('/')[-1][:6]
  dst=C/(key+'.json')
  if dst.exists():continue
  try:
   tail,h=load(url,{'Range':'bytes=-12000'})
   delta=int(h['content-range'].split('/')[1])-len(tail)
   z=zipfile.ZipFile(io.BytesIO(tail))
   take=[i for i in z.infolist() if i.filename.split('/')[-1].upper() in ['SUBMISSION.TSV','FUND_REPORTED_INFO.TSV']]
   assert len(take)==2
   end=max(delta+i.header_offset+i.compress_size+1024 for i in take)
   assert end<20000000,end
   head,g=load(url,{'Range':f'bytes=0-{end}'})
   assert len(head)==end+1 and g['last-modified']==h['last-modified']
   summary={'file':key,'url':url,'modified':h['last-modified'],'size':delta+len(tail)}
   for i in take:
    off=delta+i.header_offset
    assert head[off:off+4]==b'PK\x03\x04'
    a=off+30+sum(struct.unpack_from('<HH',head,off+26))
    raw=head[a:a+i.compress_size]
    data=zlib.decompress(raw,-15) if i.compress_type==8 else raw
    assert len(data)==i.file_size and zlib.crc32(data)==i.CRC
    name=i.filename.split('/')[-1].upper().split('.')[0]
    summary[name]=hashlib.sha256(data).hexdigest()
    (C/(key+name+'.gz')).write_bytes(gzip.compress(data,compresslevel=2,mtime=0))
   dst.write_text(json.dumps(summary))
   print(key,summary['modified'],flush=True)
  except Exception as e:print('ERROR',key,repr(e),flush=True)
if __name__=='__main__':run()
