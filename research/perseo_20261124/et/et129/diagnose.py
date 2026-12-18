"""Exploratory attribution on existing paths. Only paired common ET99 windows."""
from evaluate import *
def bridge(m):
    import engine96 as e
    lab=rd('et99/out/scored_held.csv').query('market==@m and scored').set_index(['date','ticker'])
    pairs=rd(out/'pairs.csv').query('market==@m').dropna()
    v=read(m,'nav').set_index('date')
    o=read(m,'orders')
    rows=[]
    with e.data(m) as h:
        for u in pairs.itertuples():
            start=u.date;end=lab.loc[(start,u.a),'end']
            assert end==lab.loc[(start,u.b),'end']
            k=h.days.get_loc(start);l=h.days.get_loc(end)
            i=h.names.get_indexer([u.a,u.b]);assert min(i)>=0
            next_event=k+1+int(np.flatnonzero(h.q['events'][k+1:])[0])
            assert next_event<=l
            def gap(j):
                r=h.q['O'][j,i]/h.q['O'][k,i]-1
                return r[0]-r[1]
            assert abs(gap(l)-u.observed)<1.e-8
            shorter=gap(next_event) if h.q['observed'][next_event,i].all() else np.nan
            w=o[(o.date>=start)&(o.date<end)]
            z=dict(market=m,date=start,end=end,correct=u.forecast*u.observed>0,mse=(u.forecast-u.observed)**2,
                null=u.observed**2,month=u.contribution_bp,native=1e4*shorter*u.shift,early=next_event<l)
            for d in ['fixed','vol']:
                res=[]
                for s in ['insieme','tilt']:
                    key='UNICA-'+d+'-'+s+'-base';orders=w[w.key==key]
                    b=v.at[start,key];a=v.at[end,key]
                    res.append(np.array([a/b-1,orders.fee.sum()/b,np.log(a/b)]))
                    if s=='insieme':z[d+'_stopped']=int(orders.kind.eq('STOP').sum())
                net,cost,dlog=1e4*(res[1]-res[0])
                z[d+'_log']=dlog;z[d+'_gross']=net+cost;z[d+'_cost']=cost;z[d+'_net']=net
            rows.append(z)
    return rows
if __name__=='__main__':
    a=pd.DataFrame(sum(launch(bridge),[]));assert len(a)==170
    write(a,'bridge')
    print(a.groupby('market').mean(numeric_only=True).T)
    print(a.groupby(['market',a.vol_stopped>0])[['month','native','vol_gross','vol_net']].agg(['size','mean']).to_string())
