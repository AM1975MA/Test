from revision import *
def verify():
    dt=pd.Timestamp('2024-06-28')
    d=days('USA')
    i=d.get_loc(dt)
    sel=pd.read_csv(P/'selected.csv')
    sel=sel[sel.session.eq(str(dt.date()))]
    rev=sel.revision.iloc[0]
    keys=sorted(set(sel.ticker))
    samples={}
    for phase in ['then','now']:
        frames=[]
        for j in range(0,len(keys),5):
            name='june_'+phase+'_'+str(j)
            raw=json.loads((W/name).read_text())
            if phase=='then':assert rev in raw['sql_query']
            f=pd.DataFrame(sql(name))
            assert not f.empty and set(f.act_symbol)<=set(keys[j:j+5])
            frames.append(f)
        a=pd.concat(frames).rename(columns={'act_symbol':'ticker'})
        a.date=pd.to_datetime(a.date)
        assert not a.duplicated(['date','ticker']).any() and a.date.isin(d[i-20:i+1]).all()
        samples[phase]=a.astype(dict.fromkeys(['open','high','low','close','volume'],float))
    m=samples['then'].merge(samples['now'],on=['date','ticker'],how='outer',suffixes=('_then','_now'),validate='1:1')
    f=pd.read_parquet(P/'quarterly.parquet')
    f=f[f.date.eq(dt)&f.near].set_index('ticker')
    for t in samples:
        col='value_'+t
        m[col]=(m['close_'+t]*m['volume_'+t]).where(m['volume_'+t].gt(0)&m['close_'+t].gt(0))
        assert np.allclose(m[m.date.eq(dt)].set_index('ticker')[col].sort_index(),f[col].sort_index())
    m['revision']=rev
    m['approved_for_model']=False
    m.sort_values(['ticker','date']).to_parquet(P/'June_21.parquet',index=False)
    g=m.groupby('ticker')
    x=g.agg(adv_then=('value_then','mean'),adv_now=('value_now','mean'))
    x['complete']=g.value_then.count().eq(21)&g.value_now.count().eq(21)
    x.loc[~x.complete,['adv_then','adv_now']]=np.nan
    x['single_day_effect']=(f.volume_now*f.close_now-f.volume_then*f.close_then)/21
    x['rest_effect']=x.adv_now-x.adv_then-x.single_day_effect
    x['switch']=x.complete&(x.adv_then.ge(1e6)!=x.adv_now.ge(1e6))
    x['screen_then']=x.adv_then.ge(1e6)&x.complete
    x['screen_now']=x.adv_now.ge(1e6)&x.complete
    x['isolated_switch']=f['switch']
    x['new_entry']=x['switch']&x.screen_now
    x['exit']=x['switch']&x.screen_then
    x['date']=dt
    x['approved_for_model']=False
    x.to_csv(P/'June_summary.csv')
    assert set(x.index)==set(keys)
    js('june',dict(symbols=len(keys),rows=len(m),complete=x.complete.sum(),switched=x['switch'].sum(),entry=x.new_entry.sum(),exit=x.exit.sum(),initial=x.isolated_switch.sum(),
        confirmed=(x['switch']&x.isolated_switch).sum(),certified=0))
    print(x[x['switch']|x.isolated_switch][['adv_then','adv_now','single_day_effect','rest_effect','switch']].round(2).to_string())
if __name__=='__main__':setup();verify()
