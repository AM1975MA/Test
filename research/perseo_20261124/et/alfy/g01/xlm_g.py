from pathlib import Path
import numpy as np,pandas as pd,openpyxl,hashlib,re
from concurrent.futures import ProcessPoolExecutor
from fetch_refs import inventory
def parse(src):
    z=openpyxl.load_workbook(open(src,'rb'),read_only=True,data_only=True)
    t=next(t for t in z if 'exchange traded funds' in t.title.lower() and 'OTC' not in t.title)
    values=t.values
    hdr=next(r for r in values if 'ISIN' in r)
    i=hdr.index('ISIN')
    a=next((j for j,v in enumerate(hdr) if 'XLM' in str(v).upper()),None)
    c=next((j for j,v in enumerate(hdr) if 'trd cry' in str(v).lower() or 'trading currency' in str(v).lower()),None)
    rows=[]
    for r in values:
        key=str(r[i]).strip()
        if re.fullmatch('[A-Z]{2}[A-Z0-9]{9}[0-9]',key):
            rows.append([src.name[5:],key,str(r[c]).strip() if c is not None else '',c is not None,r[a] if a is not None else None])
    assert len(rows)>=700
    return rows
if __name__=='__main__':
    files=sorted(Path('cache').glob('book_*'))
    m=inventory()
    assert len(files)==83 and all(hashlib.sha256(f.read_bytes()).hexdigest()==m[f.name][1] for f in files)
    with ProcessPoolExecutor(2) as pool:
        a=[i for rows in pool.map(parse,files) for i in rows]
    x=pd.DataFrame(a,columns=['period_end','asset','ccy','explicit','xlm'])
    x.period_end=pd.to_datetime(x.period_end)
    db=pd.read_parquet('private/db.parquet')
    assert db.key.equals(x.asset) and db.period_end.equals(x.period_end)
    x['xlm']=pd.to_numeric(x.xlm,errors='coerce')
    x=x[~x.explicit|x.ccy.eq('EUR')].copy()
    x['valid']=~x.duplicated(['period_end','asset'],False)&x.xlm.gt(0)&np.isfinite(x.xlm)
    x.groupby('period_end').agg(n=('asset','size'),currency=('explicit','max'),valid=('valid','sum')).to_csv('results/xlm_files.csv')
    x.loc[x.valid,['period_end','asset','explicit','xlm']].to_parquet('private/xlm.parquet',index=False)
    print(x.groupby('explicit').valid.agg(['size','sum']))
