"""Obtain the two publicly available sessions of delayed pre-trade quotes."""
import subprocess,os,json,gzip,hashlib,csv
from pathlib import Path
C=Path('cache')
def run():
 files=[f'{p}-pretrade-2026-12-{day}T{hm}.json.gz' for p in ['DETR','DGAT'] for day in [29,30] for hm in ['08_31','09_00','11_00','14_30'] if not (day==30 and hm=='14_30')]
 base='https://mfs.deutsche-boerse.com/api/download/'
 def valid(f):
  try:
   with gzip.open(C/f) as g:return bool(json.loads(g.readline())['side'])
  except Exception:return False
 for j in range(3):
  todo=[f for f in files if not valid(f)]
  if not todo:break
  args=['curl','-LsS','--max-time','90','--output',os.devnull,'https://storage.googleapis.com/']
  for f in todo:args+=['-o',str(C/f),base+f]
  subprocess.run(args+['-w','%{response_code} %{time_total} %{size_download}\\n'])
  print('verified headers',sum(map(valid,files)),flush=True)
 with open('results/eu_sources.csv','w') as stream:
  w=csv.writer(stream);w.writerow(['file','url','size','sha256','valid'])
  for f in files:
   ok=valid(f)
   with open(C/f,'rb') as src:sha=hashlib.file_digest(src,'sha256').hexdigest()
   w.writerow([f,base+f,(C/f).stat().st_size,sha,ok])
if __name__=='__main__':run()
