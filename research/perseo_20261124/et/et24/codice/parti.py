"""Mantiene invariato il CSV decompresso e lo rende consultabile per semestre."""
from comune import *
import gzip,contextlib
folder=RES/'previsioni'
folder.mkdir(exist_ok=True)
with gzip.open(RES/'previsioni_mese.csv.gz','rb') as f,contextlib.ExitStack() as stack:
    header=next(f)
    files={}
    for line in f:
        date=line.split(b',')[2].decode()
        code=date[:4]+'S'+('1' if date[5:7]<='06' else '2')
        if code not in files:
            files[code]=stack.enter_context(gzip.GzipFile(str(folder/(code+'.csv.gz')),'wb',mtime=0))
            files[code].write(header)
        files[code].write(line)
def digest(lines):
    codes=[]
    for line in lines:codes.append(hashlib.sha256(line).digest())
    return sorted(codes)
def blocks():
    for src in sorted(folder.glob('*.csv.gz')):
        with gzip.open(src,'rb') as f:
            assert next(f)==header
            yield from f
with gzip.open(RES/'previsioni_mese.csv.gz','rb') as f:
    assert next(f)==header
    assert digest(f)==digest(blocks())
