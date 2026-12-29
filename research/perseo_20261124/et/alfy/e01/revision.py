from collect import *
import numpy as np
def side(dt,tag,keys,rev):
    name=tag+'_'+str(dt.date())
    meta=json.loads((W/name).read_text())
    assert meta['query_execution_status']=='Success' and len(meta['rows'])<1000
    if 'then' in tag:assert "AS OF '"+rev+"'" in meta['sql_query']
    else:assert 'AS OF' not in meta['sql_query']
    fields=['date','act_symbol','open','high','low','close','volume']
    x=pd.DataFrame(sql(name),columns=fields).rename(columns={'act_symbol':'ticker'})
    x.date=pd.to_datetime(x.date)
    x=x.astype({k:float for k in fields[2:]})
    assert x.date.le(dt).all() and set(x.ticker).issubset(keys) and not x.duplicated(['date','ticker']).any()
    return x
def run():
    sel=pd.read_csv(P/'selected.csv',parse_dates=['session','date'])
    log=pd.read_csv(D/'USA_log.csv',parse_dates=['session']).set_index('session')
    cal=days('USA')
    basket={'SPY','ITB','GLD','AGG','QQQ','DIA','IWM','EFA','TLT','VTI'}
    rows=[];full=[];stats=[]
    for dt,p in sel.groupby('session'):
        rev=log.loc[dt,'commit_hash']
        i=cal.get_loc(dt)
        assert p.date.eq(cal[i-1]).all() and p.revision.eq(rev).all() and len(p)==26
        for win in (False,True):
            if win and not (W/('fullthen_'+str(dt.date()))).exists():continue
            if win:keys=sorted(set(p.nsmallest(5,'distance').ticker)|{'SPY'})
            else:keys=sorted(set(p.ticker)|basket)
            dates=cal[i-20:i+1] if win else cal[i:i+1]
            idx=pd.MultiIndex.from_product([dates,keys],names=['date','ticker']).to_frame(index=False)
            prefix='full' if win else ''
            a,b=(side(dt,prefix+tag,keys,rev) for tag in ['then','now'])
            c=idx.merge(a,on=['date','ticker'],how='left',validate='1:1').merge(b,on=['date','ticker'],how='left',suffixes=('_then','_now'),validate='1:1')
            c['session']=dt
            c['near']=c.ticker.isin(p.ticker)
            c['revision']=rev
            c['logged']=log.loc[dt,'recorded']
            c['matched']=c.close_then.gt(0)&c.close_now.gt(0)
            fields=['open','high','low','close','volume']
            for f in fields:c[f+'_changed']=c.matched&c[f+'_then'].ne(c[f+'_now'])
            c['changed']=c[[f+'_changed' for f in fields]].any(axis=1)
            c['value_then']=c.close_then*c.volume_then
            c['value_now']=c.close_now*c.volume_now
            c['known_at_cutoff']=False
            if win:
                full.append(c)
                continue
            c['mean20_fixed']=c.ticker.map(p.set_index('ticker').before20)
            c['eligible_comparison']=c.matched&c.near&c.volume_then.gt(0)&c.volume_now.gt(0)
            for phase in ('now','then'):
                c['adv_'+phase]=((c.mean20_fixed*20+c['value_'+phase])/21).where(c.eligible_comparison)
            c['switch']=c.eligible_comparison&(c.adv_then.ge(1e6)!=c.adv_now.ge(1e6))
            rows.append(c)
    z=pd.concat(rows)
    z.to_parquet(P/'quarterly.parquet',index=False)
    z.groupby('session')[['near','matched','changed','open_changed','high_changed','low_changed','close_changed','volume_changed','eligible_comparison','switch']].sum().to_csv(R/'vintage_dates.csv')
    b=pd.concat(full)
    b.to_parquet(P/'full_windows.parquet',index=False)
    g=b.groupby(['ticker','session'])
    stats=g[['value_then','value_now']].mean().rename(columns={'value_then':'adv_old','value_now':'adv_new'})
    stats['complete']=g.matched.sum().eq(21)&g.volume_then.min().gt(0)&g.volume_now.min().gt(0)
    stats['switch']=stats.complete&(stats.adv_old.ge(1e6)!=stats.adv_new.ge(1e6))
    stats['diff_bps']=((stats.adv_new/stats.adv_old-1)*10000).where(stats.complete)
    stats.loc[~stats.complete,['adv_old','adv_new']]=np.nan
    stats.to_csv(P/'full_comparison.csv')
    r=stats[stats.complete]
    js('revisions',dict(sessions=z.date.nunique(),expected=len(z),paired=z.matched.sum(),missing=(~z.matched).sum(),changes=z.changed.sum(),by_field={k:z[k+'_changed'].sum() for k in fields},
        observable=z.eligible_comparison.sum(),switch=z['switch'].sum(),full_windows=len(stats),complete=len(r),changed_full=int(r.diff_bps.abs().gt(.00001).sum()),switch_full=r['switch'].sum(),max_bps=round(r.diff_bps.abs().max(),5),certified=0))
if __name__=='__main__':setup();run()
