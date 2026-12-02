"""Riscarica i documenti pubblici State Street e le sole tre tabelle SEC necessarie."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import argparse
import struct
import zlib
import pandas as pd

HERE=Path(__file__).resolve().parent
HEAD={'User-Agent':'Mozilla/5.0 (compatible; public historical ETF research)'}
SEC='https://www.sec.gov/files/dera/data/form-n-port-data-sets/'
TABLES=('SUBMISSION.tsv','FUND_REPORTED_INFO.tsv','MONTHLY_TOTAL_RETURN.tsv')

def public(url,segment=None):
    headers=dict(HEAD)
    if segment:
        headers['Range']='bytes='+segment
    with urlopen(Request(url,headers=headers),timeout=45) as response:
        if segment:
            expected=segment.split('-')[0]
            received=response.headers.get('Content-Range','')
            if response.status!=206 or (expected and not received.startswith('bytes '+expected+'-')):
                raise ValueError(f'Risposta parziale non verificata per {url}')
        return response.read()

def sec_tables(cache,quarter):
    directory=cache/'sec'/quarter
    directory.mkdir(exist_ok=True,parents=True)
    if all((directory/name).exists() for name in TABLES):
        return
    url=SEC+quarter+'_nport.zip'
    try:
        read_members(url,directory)
    except (OSError,ValueError,zlib.error):
        read_members(url+'?quarter='+quarter,directory)
    if not all((directory/name).exists() for name in TABLES):
        raise ValueError(quarter)

def read_members(url,directory):
    tail=public(url,'-65536')
    k=tail.index(b'PK\x01\x02')
    while tail[k:k+4]==b'PK\x01\x02':
        header=struct.unpack_from('<4s6H3I5H2I',tail,k)
        n,ext,comment=header[10:13]
        name=tail[k+46:k+46+n].decode()
        if name in TABLES:
            offset,size=header[-1],header[8]
            data=public(url,f'{offset}-{offset+size+2047}')
            if data[:4]!=b'PK\x03\x04':
                raise ValueError(name)
            nfile,extra=struct.unpack_from('<HH',data,26)
            start=30+nfile+extra
            raw=zlib.decompress(data[start:start+size],-15)
            if len(raw)!=header[9] or zlib.crc32(raw)!=header[7]:
                raise ValueError(f'CRC non valido per {name}')
            (directory/name).write_bytes(raw)
        k+=46+n+ext+comment

def run(cache):
    cache.mkdir(exist_ok=True,parents=True)
    (cache/'hist').mkdir(exist_ok=True)
    manifest=pd.read_csv(HERE/'fonti'/'STATE_STREET.csv')
    manifest[['isin','ticker','ccy']].to_csv(cache/'fund_meta.csv',index=False)
    def fund(row):
        file=cache/'hist'/(row.isin+'.xlsx')
        if not file.exists():
            file.write_bytes(public(row.url))
        return row.isin,sha256(file.read_bytes()).hexdigest()==row.sha256
    with ThreadPoolExecutor(4) as pool:
        checks=list(pool.map(fund,manifest.itertuples()))
    pd.DataFrame(checks,columns=['isin','identico_al_download_iniziale']).to_csv(cache/'verifica_state_street.csv',index=False)
    if not (cache/'Tick').exists():
        (cache/'Tick').write_bytes(public('https://www.sec.gov/files/company_tickers_mf.json'))
    quarters=[str(p).lower() for p in pd.period_range('2019Q4','2026Q3',freq='Q')]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda q:sec_tables(cache,q),quarters))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    run(p.parse_args().cache.resolve())
