"""Original iXLM workbooks for the G2 monthly reference calendar."""
from pathlib import Path
import pandas as pd,numpy as np,openpyxl,hashlib,re
from concurrent.futures import ProcessPoolExecutor
P=Path('private')
R=Path('results')
def extract(f):
    with open(f,'rb') as raw:
        book=openpyxl.load_workbook(raw,read_only=True,data_only=True)
        ts=[t for t in book if t.title.lower().strip() in ['ixlm etf','ixlm','ixlm etfs']]
        if len(ts)!=1:return [],'no ETF sheet'
        stream=ts[0].values
        h=next((r for r in stream if 'ISIN' in r),None)
        if not h:return [],'no ISIN'
        fields=[str(v).replace(' ','').replace('–','-').replace('\n','').lower() for v in h]
        if not all(v in fields for v in ['09:00-09:30','15:30-16:00']):return [],'times missing '+str(fields[:8])
        a,b,i=map(fields.index,['09:00-09:30','15:30-16:00','isin'])
        c=next((j for j,v in enumerate(fields) if v in ['trdcry','tradingcurrency','currency']),None)
        if c is None and any('curr' in x or 'cry' in x for x in fields):raise ValueError(fields)
        z=[]
        for r in stream:
            key=str(r[i]).strip()
            if re.fullmatch('[A-Z]{2}[A-Z0-9]{9}[0-9]',key):
                z.append([f.name[5:],key,str(r[c]).strip() if c is not None else '',c is not None,r[a],r[b]])
        return z,'ok'
if __name__=='__main__':
    files=sorted(Path('../g01/cache').glob('book_*'))
    manifest=pd.read_csv('../g01/results/input_status.csv').set_index('key')
    assert len(files)==83 and all(hashlib.sha256(f.read_bytes()).hexdigest()==manifest.at[f.name,'expected_sha256'] for f in files)
    with ProcessPoolExecutor(4) as pool:
        out=list(pool.map(extract,files))
    x=pd.DataFrame([i for rows,status in out for i in rows],columns=['period_end','asset','ccy','explicit','am','pm'])
    for k in ['am','pm']:
        x[k]=pd.to_numeric(x[k],errors='coerce')
        x.loc[~np.isfinite(x[k])|(x[k]<=0),k]=np.nan
    a=x.loc[~x.explicit|x.ccy.eq('EUR')].copy()
    a=a[~a.duplicated(['period_end','asset'],keep=False)].copy()
    a['paired']=a.am.notna()&a.pm.notna()
    info=pd.DataFrame([[f.name[5:],len(rows),status,manifest.at[f.name,'expected_sha256']] for f,(rows,status) in zip(files,out)],
                      columns=['period_end','source_rows','status','sha256']).set_index('period_end')
    info=info.join(a.groupby('period_end').agg(unique_rows=('asset','size'),currency=('explicit','max'),morning=('am','count'),afternoon=('pm','count'),both=('paired','sum')))
    info.to_csv(R/'ixlm_source.csv')
    print(info[info.both.isna()|info.both.eq(0)].to_string(),len(a),a.paired.sum(),flush=True)
    a['period_end']=pd.to_datetime(a.period_end)
    a.to_parquet(P/'ixlm.parquet',index=False,compression='zstd')
