"""Private origin file. Only historical fields from TC10 and marginal paths from KR12 enter the predictor."""
from motore_kr import tc, D, O, S, R, signals, calendar, save, np, pd
def main():
    src=R/'kr'/'private'
    x=pd.read_parquet(src/'index.parquet',columns=['area','data','adv','j'])
    raw=np.load(src/'kronos.npy').astype(float)
    rr=raw[:,:,21]/raw[:,:,0]-1
    assert np.isfinite(rr).all() and len(x)==len(rr) and x.index.equals(pd.RangeIndex(len(x)))
    x=x.assign(p=(rr<0).mean(1),L=-np.minimum(rr,0).mean(1),H=np.where(rr>=.1,rr,0).mean(1),
               G=np.where((rr>=0)&(rr<.1),rr,0).mean(1),pH=(rr>=.1).mean(1))
    agg=x.groupby(['area','data'])[['p','L','H','G','pH']].mean().reset_index()
    agg['A']=agg.L/agg.p
    agg['U']=(agg.H+agg.G)/(1-agg.p)
    s=signals()
    agg=agg.merge(s,on=['area','data'],validate='one_to_one')
    np.testing.assert_allclose(agg.K,agg.G+agg.H-agg.L,atol=1.e-12)
    prev=pd.read_parquet('p10/caratteristiche.parquet',columns=['area','data','rialzi','ampiezza'])
    rows=[];cc=[];checks=[]
    for m in tc.AREAS:
        e,d,ix,names,j,w,q,run=tc.markets(m)
        c,o=calendar(m,d,s)
        c=c[c.mese>='2025-01'].reset_index(drop=True)
        assert len(c)==22
        c.segnale=pd.to_datetime(c.segnale)
        with np.load(f'p09/{m}_conti.npz') as z:
            dates=d[ix:];fx=tc.rates(m,dates);cap=round(10000*fx[0],2)
            nav=z['2024_c1_Z']/fx
            for sc in S:
                for base in ('Z','I150'):
                    y,orders,*_=run(j,sc,base,ix,cap)
                    t='2024_'+sc+'_'+base
                    np.testing.assert_array_equal(y,z[t]);np.testing.assert_array_equal(orders,z[t+'_ordini'])
                    err,mc,_=tc.audit(e,orders,ix,y,sc,cap)
                    checks.append(dict(area=m,base=base,scenario=sc,scarto_nav=abs(y-z[t]).max(),scarto_contabile=err,
                       date_origine=len(o),finestre=len(c),segnali=int(c.K.notna().sum()),fine=dates[-1].date()))
        c['esito_mese']=nav[c.stop+1-ix]/nav[c.h+1-ix]-1
        cc.append(c[['area','mese','prima','fine','chiusura','segnale','h','stop','esito_mese']])
        u=agg[(agg.area==m)&(agg.data<'2026-10-01')].merge(prev,on=['area','data'],validate='one_to_one')
        t=dates.get_indexer(u.data);assert (t>=21).all() and (t+22<len(dates)).all() and len(u)==len(o)
        u['z21']=nav[t]/nav[t-21]-1
        u['vol']=pd.Series(nav).pct_change().rolling(21).std().to_numpy()[t]
        u['y']=nav[t+22]/nav[t+1]-1;u['fine21']=dates[t+22]
        u['ammesso']=pd.Series(dates).shift(-27).to_numpy()[t]
        assert u.drop(columns='ammesso').notna().all().all()
        assert np.all(u.fine21>u.data) and np.all(u.ammesso.isna()|(u.ammesso>u.fine21))
        rows.append(u)
    a=pd.concat(rows).sort_values(['data','area']).reset_index(drop=True)
    b=pd.concat(cc,ignore_index=True)
    assert len(b)==66 and len(a)==351
    a.to_parquet(D/'origini.parquet',index=False)
    b.to_parquet(D/'mesi.parquet',index=False)
    save(checks,'controlli')
    print(pd.DataFrame(checks).groupby('area').first());print('scarto massimo',max(r['scarto_contabile'] for r in checks))
if __name__=='__main__':main()
