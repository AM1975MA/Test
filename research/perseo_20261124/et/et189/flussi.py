"""Raccoglie gli ordini senza perdita, nell'ordine delle righe di esclusioni. Verifica lettura integrale."""
from pathlib import Path
import zstandard as zstd,sys,hashlib,struct
P=Path(__file__).resolve().parents[1]/'tmp189'
def blocks(f):
 while h:=f.read(4):
  n=struct.unpack('<I',h)[0];b=f.read(n);assert len(b)==n;yield b
def read(m):
 with open(P/f'ordini_{m}.zst','rb') as f:
  with zstd.ZstdDecompressor().stream_reader(f) as r:
   yield from blocks(r)
def checksum(s,q):
 s.update(struct.pack('<I',len(q)));s.update(q)
def pack(m):
 h=hashlib.sha256();raw=P/f'eseguiti_{m}.zst'
 with open(raw,'rb') as f,open(P/f'ordini_{m}.zst','wb') as out:
  orig=zstd.ZstdDecompressor()
  with zstd.ZstdCompressor(level=7).stream_writer(out) as w:
   for b in blocks(f):
    code=orig.decompress(b);checksum(h,code)
    w.write(struct.pack('<I',len(code)));w.write(code)
 s=hashlib.sha256()
 for code in read(m):checksum(s,code)
 assert s.digest()==h.digest()
 print(m,h.hexdigest(),flush=True)
if __name__=='__main__':
 for m in (sys.argv[1:] or ['TR','USA','EU']):pack(m)
