from ingest import *
def direct():
    parts=[]
    for file in sorted(W.glob('gap_20*')):
        j=json.loads(file.read_bytes())
        assert j['query_execution_status']=='Success' and len(j['rows'])<1000
        if not j['rows']:continue
        x=pd.DataFrame(j['rows']).rename(columns={'act_symbol':'key'})
        assert x.date.eq(file.name.split('_')[1]).all()
        x.date=pd.to_datetime(x.date)
        for k in ['open','high','low','close','volume']:x[k]=x[k].astype(float)
        parts.append(x)
    data=pd.concat(parts,ignore_index=True)
    assert not data.duplicated(['key','date']).any()
    return data
def calibrate(ori,additional,good,lag):
    # A missing ETF bar can be kept for comparison even if it is ineligible for research.
    # Require previous price-scale confirmation when both sources cover the previous session.
    pa=good(ori)&(ori[4]>0)
    pb=good(additional)&(additional[4]>0)
    with np.errstate(divide='ignore',invalid='ignore'):
        tight=pa&pb&(abs(ori[3]/additional[3]-1)<.002)
        price_before=pd.DataFrame(np.where(pa,ori[3],np.nan)).shift(1).ffill(limit=7).to_numpy()
        closeby=abs(additional[3]/price_before-1)<.15
    quotes=(~pa)&pb&closeby
    conflict=(lag(pa&pb)==1)&(lag(tight)!=1)
    return quotes&~conflict,lag(tight)==1
