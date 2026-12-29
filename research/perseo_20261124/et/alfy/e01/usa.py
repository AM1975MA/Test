"""Retrospective event evidence. No trade from a missing, recycled or zero-volume bar."""
from collect import *
from lxml import html
FIELDS=['open','high','low','close','volume']
def data():
    m=pd.read_csv('usa_notices.csv',parse_dates=['date'])
    p=pd.read_csv(D/'USA_exit_priority.csv',parse_dates=['month']).query('priority')
    assert set(p.key)==set(m.key) and len(m)==36
    m=m.merge(p[['key','SERIES_ID','SERIES_NAME','month','outside','observed_until']],validate='1:1')
    assert m.date.isin(days('USA')).all()
    log=pd.read_csv(R/'chart.csv').set_index('key')
    bars=[]
    for k in m.key:
        name='cx_'+k
        f=W/name
        if not f.exists() or str(log.loc[name,'status'])!='200':continue
        assert check_hash(f)==log.loc[name,'sha256']
        s=html.parse(f)
        title=s.xpath('//title/text()')[0]
        assert title.startswith(k+' Historical Prices')
        for r in s.xpath('//table/tbody/tr'):
            cells=[a.text_content().strip().replace(',','') for a in r.xpath('./td')]
            if len(cells)<7 or not re.fullmatch(r'20\d\d-\d\d-\d\d',cells[0]):continue
            if DAY.strftime('%Y-%m-%d')<=cells[0]<=END.strftime('%Y-%m-%d'):
                bars.append([k,cells[0],title,log.loc[name,'url'],*cells[1:5],cells[6]])
    q=pd.DataFrame(bars,columns=['key','date','title','price_link']+FIELDS)
    q.date=pd.to_datetime(q.date)
    for c in FIELDS:q[c]=pd.to_numeric(q[c],errors='coerce')
    q=q.merge(m[['key','date']].rename(columns={'date':'scheduled'}),on='key',validate='m:1')
    q['extra']=q.date.gt(q.scheduled)
    q['wrong_identity']=q.key.isin(['WBIE','CHAD'])
    extras=q.groupby('key').extra.sum()
    cx=q[q.scheduled.eq(q.date)].copy()
    cx.to_csv(P/'chart_check.csv',index=False)
    m=m.join(extras.rename('after_day'),on='key')
    assert (cx.volume.notna()).all()
    live=pd.DataFrame(sql('specific')).rename(columns={'act_symbol':'key'})
    live.date=pd.to_datetime(live.date)
    live=live.astype(dict.fromkeys(FIELDS,float))
    base=primary_price(m.key,FIELDS)
    d=m.merge(cx[['key','date','price_link']+FIELDS],on=['key','date'],how='left',validate='1:1').rename(columns={k:k+'_cx' for k in FIELDS})
    for src,frame in [('db',base),('fresh',live)]:
        d=d.merge(frame.rename(columns={k:k+'_'+src for k in FIELDS}),on=['key','date'],how='left',validate='1:1')
    for s in ('cx','db','fresh'):
        o,h,l,c,v=[d[k+'_'+s] for k in FIELDS]
        ok=o.gt(0)&c.gt(0)&l.gt(0)&l.le(np.minimum(o,c))&h.ge(np.maximum(o,c))&v.gt(0)&v.mod(1).eq(0)
        if s=='cx':ok&=~d.key.isin(['WBIE','CHAD'])
        d['valid_'+s]=ok
    raw=d.close_db.where(d.valid_db)
    fresh=d.close_fresh.where(d.valid_fresh)
    cx=d.close_cx.where(d.valid_cx)
    ref=fresh.combine_first(raw)
    d['diff_bps']=(cx/ref-1)*10000
    d['archive_disagreement']=(fresh/raw-1).abs().gt(.0015)
    d['pair_support']=d.diff_bps.abs().lt(15)&~d.archive_disagreement
    d['close_candidate']=ref.combine_first(cx)
    d['both_months']=d.month.dt.to_period('M').eq(d.date.dt.to_period('M'))
    d['manual']=d.key.isin(['RUSL','IRET','BTEC','ISEM','IUSS'])
    d['rule_excluded']=d.kind.isin(['inverse','leveraged'])
    d['consistent']=d.close_candidate.notna()&~d.manual&~d.archive_disagreement&~d.diff_bps.abs().ge(15)
    d['evidence']=np.select([d.close_candidate.isna(),~d.consistent,d.pair_support],['no_positive_volume','manual_review','two_feeds'],default='one_feed')
    d['strict_01D']=d.consistent&d.both_months&~d.kind.str.startswith('planned')
    d['known_at_decision']=False
    d['execution_authorized']=False
    d.to_csv(P/'USA_36.csv',index=False)
    ledger=pd.read_csv(D/'USA_899.csv',keep_default_na=False,na_values=[''])
    z=ledger.merge(d[['SERIES_ID','date','evidence','strict_01D','close_candidate','consistent','document','kind','successor','ratio']],on='SERIES_ID',how='left',validate='1:1')
    assert not (z.evidenced_last_price.notna()&z.date.notna()).any()
    z['reconciled_E']=z.evidenced_last_price.combine_first(z.close_candidate.where(z.strict_01D.eq(True)))
    z['reconciled_day_E']=pd.to_datetime(z.day).combine_first(z.date).where(z.reconciled_E.notna())
    z['approved_for_model']=False
    z.to_csv(P/'USA_899_E.csv',index=False)
    js('us',dict(scope=len(d),candidates=d.close_candidate.count(),consistent=d.consistent.sum(),strict=d.strict_01D.sum(),
        old_count=z.evidenced_last_price.count(),new_count=z.reconciled_E.count(),by_status=d.evidence.value_counts().to_dict(),
        outside_prior=int(d.outside.sum()),outside_resolved=(d.outside&d.consistent).sum(),inadmissible=d.rule_excluded.sum(),
        unresolved=d.loc[~d.consistent,'key'].tolist(),certified=0))
if __name__=='__main__':setup();data()
