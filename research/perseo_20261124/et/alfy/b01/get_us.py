from sources import root
import sys,urllib.request,shutil,hashlib,zipfile,os
from pathlib import Path
src={'us_prices':'benjaminpo/finance-dataset?datasetVersionNumber=116','us_old':'malik1641/stocks-and-etfs-prices?datasetVersionNumber=1'}
def retrieve(k):
    u='https://www.kaggle.com/api/v1/datasets/download/'+src[k]
    p=root/(k+'.zip')
    if not p.exists():
        with urllib.request.urlopen(u,timeout=100) as response:
            print(response.status,response.headers.get('Content-Type'),response.headers.get('Content-Length'),flush=True)
            with p.with_suffix('.part').open('wb') as f:
                shutil.copyfileobj(response,f,1<<20)
        assert zipfile.is_zipfile(p.with_suffix('.part'))
        os.replace(p.with_suffix('.part'),p)
    with p.open('rb') as f:
        sha=hashlib.file_digest(f,'sha256').hexdigest()
    Path('results/'+k+'.sha256').write_text(sha+'  '+p.name+'\n')
    with zipfile.ZipFile(p) as z:
        print(len(z.filelist),[i for i in z.namelist() if '/SPY.' in i][:4])
if __name__=='__main__':retrieve(sys.argv[1])
