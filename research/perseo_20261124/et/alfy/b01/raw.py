"""One source at a time. Never reads the EQ17 adjustment table or optimized bars."""
from pathlib import Path
import io,hashlib,gzip,zipfile,json,os
from functools import lru_cache
import numpy as np
import pandas as pd
import exchange_calendars as ec
from src.gates import require
from src.data import C
from sources import root
P=root.parent
BASE=Path(os.environ.get('ALFY_ARCHIVES','../../inputs'))
START='2019-01-01'
DAY='2020-01-02'
END='2026-11-02'
FIELDS=['open','high','low','close','volume']
MIC={'GER':'XETR','MIL':'XMIL','PAR':'XPAR','AMS':'XAMS','NGM':'XNAS','BTS':'XNYS','PCX':'XNYS'}
@lru_cache(maxsize=None)
def sessions(venue):
    return ec.get_calendar(venue).sessions_in_range(START,END)
def archive(prefix):
    file=next(BASE.rglob(prefix+'*.zip'))
    specs={x.split('  ')[1]:x.split('  ')[0] for x in Path('../inputs.sha256').read_text().splitlines()}
    with file.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==specs[file.name]
    return zipfile.ZipFile(file)
def date_index(ts,tz):
    return pd.to_datetime(np.asarray(ts),unit='s',utc=True).tz_convert(tz).tz_localize(None).normalize()

def chart(blob,expected,sym,currency):
    if hashlib.sha256(blob).hexdigest()!=expected:raise ValueError(sym+' hash')
    j=json.loads(blob)['chart']['result'][0]
    m=j['meta']
    assert m['symbol']==sym and m['currency']==currency and m['instrumentType']=='ETF',sym
    venue=MIC[m['exchangeName']]
    ds=date_index(j['timestamp'],m['exchangeTimezoneName'])
    a=pd.DataFrame(j['indicators']['quote'][0],index=ds)[FIELDS].astype(float)
    a['adj']=np.asarray(j['indicators']['adjclose'][0]['adjclose'],float)
    dup=ds.duplicated(keep=False)
    frame=a.loc[~dup].sort_index().copy()
    frame['dist']=0.
    frame['split']=1.
    missing_events=0
    events=[]
    for typ,actions in j.get('events',{}).items():
        if typ not in ('dividends','splits','capitalGains'):raise ValueError(typ)
        for action in actions.values():
            date=date_index([action['date']],m['exchangeTimezoneName'])[0]
            if str(date.date())>END or str(date.date())<START:continue
            val=action['numerator']/action['denominator'] if typ=='splits' else action['amount']
            events.append((date,typ,val))
            if date not in frame.index or date not in sessions(venue):
                missing_events+=1
                continue
            if typ=='splits':frame.at[date,'split']*=val
            else:frame.at[date,'dist']+=val
    relevant=(ds>=START)&(ds<=END)
    off=int((relevant&~ds.isin(sessions(venue))).sum())
    df=frame.loc[frame.index.isin(sessions(venue))]
    return df,venue,dict(exchange=m['exchangeName'],timezone=m['exchangeTimezoneName'],
       duplicates=int((relevant&dup).sum()),off=off,orphan=missing_events),events

def run():
    require()
    z=archive('OLC108')
    a=pd.read_csv(z.open('OLC108/data/UNIVERSE_COVERAGE.csv'))
    w=archive('Perseo_W18')
    g=pd.read_csv(w.open('W18/privato/anagrafica.csv'))
    # Include short histories as well. Never condition intake on future days of history.
    o=a[(a.instrument_type=='ETF')&(a.status=='DOWNLOADED')&(a.provider_currency=='EUR')&(a.provider_type=='ETF')]
    rows=[];ev=[];frames=[]
    def add(src,key,sym,b,sha,ccy,tag,first):
        df,venue,attr,events=chart(b,sha,sym,ccy)
        rid=len(rows)
        rows.append(dict(rid=rid,src=src,key=key,symbol=sym,currency=ccy,venue=venue,
                         snapshot_status=tag,snapshot_listing=first,sha256=sha,**attr))
        ev.extend([(rid,*e) for e in events])
        frame=df.copy()
        frame['rid']=np.int32(rid)
        frames.append(frame)
    for r in o.itertuples():
        b=gzip.decompress(z.read('OLC108/data/raw/charts/'+r.symbol+'.json.gz'))
        add('OLC',a.at[r.Index,'isin'],r.symbol,b,r.raw_sha256,'EUR',r.universe_status.split(':')[0],r.listing_first_date)
    for r in g[g.ticker.notna()].itertuples():
        add('W18_'+r.area,r.id,r.ticker,w.read('W18/privato/raw/'+r.ticker+'.json'),r.sha256,
             C['currency'][r.area],r.stato,'')
    info=pd.DataFrame(rows)
    info.to_parquet(P/'chart_meta.parquet',index=False)
    pd.DataFrame(ev,columns=['rid','date','type','value']).to_parquet(P/'events.parquet',index=False)
    data=pd.concat(frames)
    data.index.name='date'
    out=data.reset_index()
    assert not out.duplicated(['date','rid']).any()
    out.to_parquet(P/'chart_prices.parquet',compression='zstd',index=False)
    print(info.groupby('src').size().to_dict(),len(out),len(ev))
if __name__=='__main__':run()
