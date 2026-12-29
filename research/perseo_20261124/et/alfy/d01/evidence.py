from common import *
import gzip,zipfile,sys
def scan():
    setup()
    # Recheck the delivered 01C snapshot and the private inputs actually used by this work.
    zpath=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/Alfy_01C.zip')
    output=[]
    with zipfile.ZipFile(zpath) as z:
        originals={name:d for d,name in [s.split('  ',1) for s in z.read('SHA256.txt').decode().splitlines()]}
        for p in [Q/'XETRA.parquet',Q/'USA_research.parquet',Q/'US_events.parquet',Q/'USA_series.csv',
                  Q/'WEB_sources.csv',Q/'XETA_exits.parquet',S/'US_filtered.csv',S/'EU_days.csv',S/'TR_days.csv']:
            h=check_hash(p)
            assert originals['alfy/c01/'+p.relative_to('../c01').as_posix()]==h
            output.append((str(p),h,'01C'))
    for f in [B/'sec_reports.parquet',B/'sec_terminations.parquet',B/'xeta.parquet',B/'TR_series.parquet',
              Q/'us_pricing.parquet',Q/'db.parquet',Q/'bins.parquet']:
        output.append((str(f),check_hash(f),'private_extract'))
    pd.DataFrame(output,columns=['path','sha256','group']).to_csv(R/'inputs.csv',index=False)
    sources=[]
    for f in sorted(R.glob('*.csv')):
        header=f.open().readline()
        if 'url' not in header or 'sha256' not in header:continue
        for row in pd.read_csv(f).itertuples():
            if pd.isna(row.sha256):continue
            assert row.sha256==check_hash(W/row.key),row.key
            sources.append((row.key,row.url,row.sha256,str(row.status)))
    for row in pd.read_csv(P/'exit_log.csv').dropna(subset=['sha256']).itertuples():
        k=row.key if row.month=='profile' else row.key+'_'+row.month
        assert hashlib.sha256(gzip.decompress((P/'ariva'/(k+'.gz')).read_bytes())).hexdigest()==row.sha256
        sources.append((k,row.url,row.sha256,row.status))
    e=pd.DataFrame(sources,columns=['key','url','sha256','status']).drop_duplicates('key')
    e.to_csv(P/'web_manifest.csv',index=False)
    js('evidence',dict(prior_snapshot=sum(g=='01C' for _,_,g in output),extracts=len(output),web_payloads=len(e),
       successful_SQL=int(e.status.eq('OK').sum()-e.key.str.fullmatch(r'[A-Z]{2}\w{10}').sum()),
       incomplete_SQL=int(e.status.str.contains('deadline').sum())))
if __name__=='__main__':scan()
