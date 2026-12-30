"""Obtain the two publicly available sessions of delayed pre-trade quotes."""
import subprocess,os,json,gzip,hashlib,csv
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
C=Path('cache')
def utc_hour(day):
 return datetime.fromisoformat(day+'T09:00:00').replace(tzinfo=ZoneInfo('Europe/Berlin')).astimezone(timezone.utc).strftime('%H')
def run(days):
 files=[f'{p}-pretrade-{day}T{utc_hour(day)}_{mm:02d}.json.gz' for p in ['DETR','DGAT'] for day in days for mm in range(6)]
 base='https://mfs.deutsche-boerse.com/api/download/'
 def valid(f):
  try:
   with gzip.open(C/f) as g:return bool(json.loads(g.readline())['side'])
  except Exception:return False
 for j in range(3):
  todo=[f for f in files if not valid(f)]
  if not todo:break
  args=['curl','-LsS','--max-time','90']
  for f in todo:args+=['-o',str(C/f),base+f]
  subprocess.run(args+['-w','%{response_code} %{time_total} %{size_download}\\n'])
  print('verified headers',sum(map(valid,files)),flush=True)
 with open('results/eu_sources.csv','w') as stream:
  w=csv.writer(stream);w.writerow(['file','url','size','sha256','valid'])
  for f in files:
   ok=valid(f)
   sha=hashlib.sha256((C/f).read_bytes()).hexdigest() if (C/f).exists() else ''
   w.writerow([f,base+f,(C/f).stat().st_size if (C/f).exists() else 0,sha,ok])
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('--days',nargs='+',default=['2026-12-29','2026-12-30'])
 args=p.parse_args()
 for s in args.days:assert datetime.fromisoformat(s).date().isoformat()==s
 run(args.days)
