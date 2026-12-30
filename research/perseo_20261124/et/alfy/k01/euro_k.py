from confirm_k import confirm
from common_k import *

import gzip,collections,re
def run(live=False):
 if not live:confirm()
 x=pd.read_parquet(P/'cohort.parquet')
 assets=set(x[x.market=='EU'].asset)
 keep={a.encode() for a in assets}
 out=[];counts=[];pat=re.compile(b'"instrumentIdentificationCode":"([^"]+)"')
 for file,sha in pd.read_csv(R/'eu_sources.csv')[['file','sha256']].to_numpy():
  path=C/file
  if not path.exists():continue
  assert digest(path)==sha
  minute=file.split('pretrade-')[-1][:16].replace('_',':')
  seen={};cnt=collections.Counter()
  with gzip.open(path) as src:
   for raw in src:
    cnt['all']+=1
    match=pat.search(raw)
    if not match or match[1] not in keep:continue
    a=json.loads(raw);cnt['matched']+=1
    sy=a['instrumentIdentificationCode'];pub=a['publicationDateAndTime'];venue=a['venue'];book=a['tradingSystem'];phase=a['tradingSystemPhase']
    assert venue.startswith('XET') if file.startswith('DETR') else venue.startswith('XGA')
    if not pub.startswith(minute) or not pub.endswith('Z') or a['priceCurrency']!='EUR' or a['priceNotation']!='MONE':
     cnt['time_currency']+=1;continue
    if not ((book in ('CLOB','RETL') and phase=='COTR') or (book=='OTHR' and phase=='SIAU')):
     cnt['other_phase']+=1;continue
    side=a['side']
    if not side.get('BUYI') or not side.get('SELL'):cnt['one_side']+=1;continue
    b=max(side['BUYI'],key=lambda x:x['price']);s=min(side['SELL'],key=lambda x:x['price'])
    if b['price']<=0 or b['price']>=s['price'] or min(s['quantity'],b['quantity'])<=0:
     cnt['locked_cross_zero']+=1;continue
    stamp=min(b['updateDateAndTime'],s['updateDateAndTime'])
    if max(b['updateDateAndTime'],s['updateDateAndTime'])>pub:
     cnt['future']+=1;continue
    k=(sy,venue,book,phase)
    if (pd.Timestamp(pub)-pd.Timestamp(stamp)).total_seconds()>60:
     cnt['stale']+=1;continue
    if k not in seen or seen[k][0]>pub:seen[k]=(pub,stamp,b['price'],b['quantity'],s['price'],s['quantity'])
  for (sy,venue,book,phase),(pub,stamp,bid,bq,ask,aq) in seen.items():
   t=pd.Timestamp(pub)
   out.append([sy,venue+'-'+book,phase,minute[:10],t.tz_convert('Europe/Berlin').strftime('%H:%M'),pub,(t-pd.Timestamp(stamp)).total_seconds(),bid,bq,ask,aq])
  counts.append(dict(file=file,kept=len(seen),**cnt));print(file,len(seen),flush=True)
 a=pd.DataFrame(out,columns=['asset','venue','phase','day','slot','stamp','lag','bid','bq','ask','aq'])
 print(a.groupby(['venue','phase']).lag.describe())
 a.to_parquet(C/'eu.parquet',index=False)
 pd.DataFrame(counts).fillna(0).to_csv(R/'eu_parse.csv',index=False)
if __name__=='__main__':run()
