"""Use the recorded hash or fail, without changing a published manifest."""
from sources import root
from pathlib import Path
import hashlib,csv,urllib.request,shutil,sys
from get_us import src

def index():
    expected={}
    for fn in ['check','esma_month','esma_week','retry_firds','ncen','us2021','web','esma_index','tr_launch_source']:
        for row in csv.DictReader(open('results/'+fn+'.csv')):
            if row['status']=='200':
                expected[row['name']]=(row['url'],row['sha256'])
    for k,url in src.items():
        expected[k+'.zip']=('https://www.kaggle.com/api/v1/datasets/download/'+url,
                             Path('results/'+k+'.sha256').read_text().split()[0])
    return expected

def verify(p,sha):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
            raise ValueError('Versione diversa da quella analizzata '+p.name)
if __name__=='__main__':
    items=index()
    for name,(url,sha) in items.items():
        if Path(name).name!=name or not url.startswith('https://'):raise ValueError(name)
        p=root/name
        if not p.exists() and sys.argv[1:]==['--fetch']:
            tmp=p.with_suffix(p.suffix+'.tmp')
            with urllib.request.urlopen(url,timeout=120) as r,tmp.open('wb') as f:
                shutil.copyfileobj(r,f)
            verify(tmp,sha)
            tmp.rename(p)
        verify(p,sha)
    print(len(items),'file verificati')
