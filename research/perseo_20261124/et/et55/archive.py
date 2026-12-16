"""Derived predictions and all six execution scenarios for Test. Keep input quotations private."""
from u55 import *
import gzip,hashlib
A=E/'tables';A.mkdir(exist_ok=True)
def write_table(a,name):
    # Keep every data row. Bound blob sizes to support retrieval with the GitHub connector.
    raw=a.to_csv(index=False,float_format='%.14g').encode()
    z=gzip.compress(raw,compresslevel=5,mtime=0)
    if len(z)>830000:
        h=len(a)//2
        write_table(a.iloc[:h],name+'_a');write_table(a.iloc[h:],name+'_b')
    else:(A/(name+'.csv.gz')).write_bytes(z)
def run():
    for key in ['159','175','191','D159','D191']:
        x=pd.read_pickle(W/key/'scores.pkl')
        pred=x[['market','date','known','ticker','active','D_LIST','ridge_raw','top_raw','native_end','native_logret']]
        write_table(pred,'rank_'+key)
        v=pd.read_csv(W/key/'pairs.csv.gz',float_precision='round_trip')
        write_table(v[['market','date','known','end','a','b','base_a','base_b','anchor','active','L','R','P','UNION','y','dd','pr','pd']],'pair_'+key)
    for k in ['nav','orders']:
        for g in ['native','accounts']:
            a=pd.concat([pd.read_csv(W/('native_'+m+'_'+k+'.csv.gz'),float_precision='round_trip') for m in ['EU','USA','TR']]) if g=='native' else pd.read_csv(W/(k+'.csv.gz'),float_precision='round_trip')
            if k=='orders':a=a.drop(columns='price')
            else:
                ids=[c for c in a if c not in ['nav','date','market']]
                a['rule']=a[ids].astype(str).agg('_'.join,axis=1)
                a=a.pivot(index=['market','date'],columns='rule',values='nav').reset_index()
            write_table(a,g+'_'+k)
if __name__=='__main__':run()
