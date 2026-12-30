import urllib.request,shutil,hashlib,zipfile,os
from pathlib import Path
src='https://www.kaggle.com/api/v1/datasets/download/leukipp/hourly-stock-prices?datasetVersionNumber=1'
p=Path('cache/us2021h.zip')
if not p.exists():
    with urllib.request.urlopen(src,timeout=140) as response:
        print(response.status,response.headers.get('Content-Type'),response.headers.get('Content-Length'),flush=True)
        with p.with_suffix('.part').open('wb') as f:shutil.copyfileobj(response,f,1<<20)
    assert zipfile.is_zipfile(p.with_suffix('.part'))
    os.replace(p.with_suffix('.part'),p)
with p.open('rb') as f:
    sha=hashlib.file_digest(f,'sha256').hexdigest()
Path('results/us_hourly.csv').write_text('url,sha256,bytes\n'+src+','+sha+','+str(p.stat().st_size)+'\n')
with zipfile.ZipFile(p) as z:
    print(len(z.filelist),[i for i in z.namelist() if '/SPY.' in i][:4])
