"""Use partial-period ESMA reference changes only as an additional diagnostic."""
from ingest import *
import collections
def extract(file):
    carry=b''
    hits=[]
    with zipfile.ZipFile(file) as z:
        with z.open(z.namelist()[0]) as stream:
            while block:=stream.read(1<<22):
                data=carry+block
                bound=data.rfind(b'</FinInstrm>')
                if bound<0:
                    if len(data)>8400000:raise ValueError(file)
                    carry=data
                    continue
                carry=data[bound+12:]
                data=data[:bound+12]
                for mark in re.finditer(b'<Id>XETA</Id>',data):
                    start=data.rfind(b'<FinInstrm>',0,mark.start())
                    stop=data.find(b'</FinInstrm>',mark.end())
                    if start<0 or stop<0:raise ValueError(file)
                    part=data[start:stop]
                    key=re.search(b'<Id>([A-Z]{2}[A-Z0-9]{9}[0-9])</Id>',part)
                    if not key:raise ValueError(file)
                    kind=part.split(b'>')[1][1:].decode()
                    hits.append((file.name[7:15],key[1].decode(),kind))
    return hits
def main():
    m=pd.read_csv(R/'del_files.csv')
    assert m.status.eq(200).all() and len(m)==57
    hits=[]
    for row in m.itertuples():
        path=W/row.key
        with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row.sha256
        items=extract(path)
        print(path.name,len(items),flush=True)
        hits+=items
    a=pd.DataFrame(hits,columns=['publication','isin','category'])
    a.publication=pd.to_datetime(a.publication,format='%Y%m%d')
    a.to_parquet(P/'deltas.parquet',index=False)
    m['publication']=pd.to_datetime(m.key.str[7:15])
    sc=m.groupby('publication').size().rename('files').to_frame()
    sc['changes']=a.groupby('publication')['isin'].nunique().reindex(sc.index,fill_value=0)
    sc.to_csv(R/'delta_dates.csv')
    print(a.category.value_counts())
if __name__=='__main__':main()
