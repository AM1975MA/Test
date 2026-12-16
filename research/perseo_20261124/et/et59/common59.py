"""Shared paths. Source observations stay in the private ET55 workspace."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'et55'))
from u55 import *
import pickle,inspect,gzip
OLD=W
OUT=HERE/'out'
TMP=HERE/'work'
TABLE=HERE/'tables'
for d in (OUT,TMP,TABLE):d.mkdir(parents=True,exist_ok=True)
def save59(rows,name):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,float_format='%.14g')
def export(df,name):
    data=gzip.compress(df.to_csv(index=False,float_format='%.14g').encode(),compresslevel=5,mtime=0)
    if len(data)>800000:
        h=len(df)//2
        export(df.iloc[:h],name+'_a');export(df.iloc[h:],name+'_b')
    else:(TABLE/(name+'.csv.gz')).write_bytes(data)
def pack(df,path):df.to_csv(path,index=False,float_format='%.14g',compression={'method':'gzip','mtime':0})
M=['USA','EU','TR']
TESTS=['CLEAN','P1','P2','P3']
KEY=['market','date']
AB=['a','b']
FIRST=pd.Timestamp('2022-01-01')
END=pd.Timestamp('2026-11-02')
def read55(n):return pd.read_csv(OLD/n/'pairs.csv.gz',parse_dates=['date','known','end'],float_precision='round_trip')
def props55(n):return pd.read_csv(O/f'proposals_{n}.csv',parse_dates=['date','known','end','last_maturity'],float_precision='round_trip')
