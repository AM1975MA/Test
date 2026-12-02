"""Conserva impronte e copertura degli archivi pubblici utilizzati nel confronto."""
from collections import Counter
import hashlib
from pathlib import Path
import sys
import pandas as pd
import ishares

HERE=Path(__file__).resolve().parent

def run(cache):
    rows=[]
    for region,pid,label in ishares.catalogue(cache):
        name=cache/'ish_raw'/(region+pid)
        url=(ishares.US if region=='us' else ishares.UK).format(pid)
        meta=name.with_suffix('.meta')
        if meta.exists():
            isin,_,ccy,url,digest=meta.read_text().split('\t')
            row=(region,pid,label,isin,ccy,url,digest,'letto')
        else:
            error=name.with_suffix('.error')
            row=(region,pid,label,None,None,url,None,error.read_text() if error.exists() else 'nessuna risposta')
        rows.append(row)
    frame=pd.DataFrame(rows,columns=['region','product_id','label','fund_key','ccy','url','sha256','esito'])
    frame.to_csv(HERE/'fonti/ISHARES.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    files=sorted((cache/'sec').glob('*/*.tsv'))+[cache/'Tick',cache/'blkus',cache/'ukproductmap']
    out=[(str(p.relative_to(cache)),len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
    pd.DataFrame(out,columns=['file','bytes','sha256']).to_csv(HERE/'fonti/INPUT.csv',index=False)

if __name__=='__main__':run(Path(sys.argv[1]))
