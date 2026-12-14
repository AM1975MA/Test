import pandas as pd,numpy as np
x=pd.read_csv('dati/letture.csv.gz',dtype={'path':str},float_precision='round_trip')
x['period']=np.where(x.plan<'2022','2020-21','2022-26')
x['origin_type']=np.where(x.origin==x.plan,'piano','interno')
out=[]
for mode,b in [('prima',x),('tutte',x),('neutra_prima',x[x.zone])]:
    b=b.sort_values(['market','plan','origin','ticker'])
    if mode!='tutte':b=b.drop_duplicates(['market','plan','ticker','signal','origin_type'])
    if mode=='prima':
        events=b[(b['sample']=='titolari')&(b.signal==78)]
        events.to_csv('risultati/D_episodi.csv',index=False)
        old=pd.read_csv('risultati/casi.csv',float_precision='round_trip').query('prev==7')
        new=events[(events.origin_type=='piano')&(events.period=='2022-26')].rename(columns={'plan':'date'})
        w=old.merge(new,on=['market','date','ticker'],validate='1:1')
        assert len(w)==len(new)==len(old)==6
        for h in ['M','5','10','21']:np.testing.assert_equal(w['ret'+h+'_x'].values,w['ret'+h+'_y'].values)
    for (m,src,period,origin,signal),g in b.groupby(['market','sample','period','origin_type','signal']):
        for h in ['M','5','10','21']:
            r='ret'+h
            f=g.dropna(subset=[r]);y=f[r];d=(y-f['other'+h]).where(~f.same).dropna()
            avg=pd.DataFrame({'plan':f.plan,'up':(y>0).astype(float),'ret':y,'vs':d}).groupby('plan').mean()
            out.append(dict(market=m,sample=src,period=period,origin=origin,signal=signal,mode=mode,h=h,total=len(g),n=len(y),nplan=len(avg),ndirect=f.direct.sum(),wins=(y>0).sum(),up=(y>0).mean(),ret=y.mean(),median=y.median(),worst=y.min(),vs=len(d),beats=(d>0).sum(),share=(d>0).mean(),spread=d.mean(),med_spread=d.median(),plan_up=avg.up.mean(),plan_ret=avg.ret.mean(),plan_spread=avg.vs.mean()))
pd.DataFrame(out).to_csv('risultati/D_passaggi.csv',index=False)
# Diagnosi di sensibilità post hoc, sulle stesse origini tra piani.
ev=pd.read_csv('risultati/D_episodi.csv',dtype={'path':str},float_precision='round_trip')
w=ev[(ev.origin_type=='interno')&(ev.period=='2022-26')&(~ev.same)].dropna(subset=['ret21','other21','retM','otherM']).copy()
plan=pd.read_csv('dati/piani.csv.gz')[['market','date','ticker','endM']].rename(columns={'date':'plan'})
w=w.merge(plan,on=['market','plan','ticker'],validate='m:1')
assert (w.origin<w.endM).all()
w['calendar_days']=(pd.to_datetime(w.endM)-pd.to_datetime(w.origin)).dt.days
w['mo']=w.plan.str[:7]
w.to_csv('risultati/D_comuni.csv',index=False)
records=[];av=[];cnt=[]
cal=pd.period_range('2022-01','2026-10',freq='M').astype(str)
for m in ['USA','EU','TR']:
    g=w[w.market==m]
    for h in ['M','21']:
        s=g['ret'+h]-g['other'+h]
        t=s.groupby(g.mo).agg(['sum','count']).reindex(cal,fill_value=0)
        av.append(t['sum'].values);cnt.append(t['count'].values)
        records.append(dict(market=m,h=h,events=len(s),months=g.mo.nunique(),median_days=g.calendar_days.median(),beats=(s>0).sum(),mean=s.mean(),median=s.median(),no_best=s.drop(s.idxmax()).mean(),no_best_month=(s.sum()-t['sum'].max())/(len(s)-t['count'][t['sum'].idxmax()]),worst=s.min(),worst_date=g.loc[s.idxmin(),'origin'],worst_name=g.loc[s.idxmin(),'ticker']))
rng=np.random.default_rng(20261214)
ix=((rng.integers(len(cal),size=(12000,10,1))+np.arange(6))%len(cal)).reshape(12000,-1)[:,:len(cal)]
num=np.asarray(av).T;den=np.asarray(cnt).T
boot=num[ix].sum(axis=1)/np.maximum(den[ix].sum(axis=1),1)
assert (den[ix].sum(axis=1)>0).all()
mu=num.sum(axis=0)/den.sum(axis=0);sd=boot.std(axis=0,ddof=1)
span=sd*np.quantile(np.max(np.abs((boot-mu)/sd),axis=1),.95)
tab=pd.DataFrame(records);np.testing.assert_allclose(mu,tab['mean'])
tab['lower']=mu-span;tab['upper']=mu+span
tab.to_csv('risultati/D_sensibilita.csv',index=False)
