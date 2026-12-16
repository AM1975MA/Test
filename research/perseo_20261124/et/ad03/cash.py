"""AD03B. Post hoc diagnostic on precomputed probabilities. No refit."""
from accounts import C,SC,frozen,cash_path,packed,ProcessPoolExecutor,mp
from report import *
MAP={'B_Path':'path_pcash','B_Base':'base_pcash','B_Freq':'cashlocal'}
def runB(key):
    m,r=key;c=C.load(m);f=frozen(m)
    flag=np.r_[np.zeros(24,bool),((f[MAP[r]]<.5)&f.complete).to_numpy()]
    t=np.where(flag[c.mi,None],cash_path(c),c.original)
    assert np.max(abs(t[:c.bound[24]]-c.original[:c.bound[24]]))<1e-10
    assert np.max(abs((t-c.original)[np.arange(c.n),c.ids[:,0]]))<1e-10
    records=[];monthly=[];orders=[];paths={'date':c.days,'rule':r}
    for sc in SC:
        x=C.simulate(c,t,c.dist,sc)
        for year in [2020,2022,2024]:
            k=x.days.searchsorted(str(year)+'-01-01')
            records.append(dict(market=m,rule=r,scenario=sc,year=year,
                fees=x.fee[x.i>=k].sum(),end_nav=x.nav[-1],**C.stats(x,year)))
        q=C.fills(x).drop(columns='price')
        q['scenario']=sc;q['rule']=r;orders.append(q);paths[sc]=x.nav
        if sc!='base':continue
        k=c.bound[24]+1
        assert np.max(abs(x.nav[:k]-c.unit.nav[:k]))<2e-6
        for i,month in enumerate(C.MONTH):
            a,b=c.cal[i:i+2];u=x.nav[a:b+1]
            monthly.append(dict(market=m,rule=r,month=month,logret=np.log(u[-1]/u[0]),low=u.min()/u[0]-1,cash=flag[i]))
    return records,monthly,pd.DataFrame(paths),pd.concat(orders)
def main():
    for m in M:C.load(m);frozen(m)
    ac=[];mo=[]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        for m in M:
            z=list(pool.map(runB,[(m,r) for r in MAP]))
            for a,b,_,_ in z:ac+=a;mo+=b
            packed(pd.concat([x[2] for x in z]),'nav_b_'+m)
            packed(pd.concat([x[3] for x in z]),'orders_b_'+m)
    save(ac,'b_accounts');save(mo,'b_months')
    acc=pd.concat([get('accounts'),get('b_accounts')],ignore_index=True)
    mon=pd.concat([get('months'),get('b_months')],ignore_index=True)
    f=observations();pred={};perf={};st=[];om=[];stats=[];years=[]
    for im,m in enumerate(M):
        a=f[f.market==m].sort_values('month').reset_index(drop=True)
        loss=lambda p:(p-a.cashwin.to_numpy())**2
        for name,v in [('Base',a.base_pcash),('Freq',a.cashlocal),('Fair',np.full(58,.5))]:
            pred[m,name]=np.asarray(loss(v)-loss(a.path_pcash))
        b=pred[m,'Base']
        ledger=mon[(mon.market==m)&(mon.month>='2022-01')].pivot(index='month',columns='rule',values='logret')
        assert list(ledger.index)==list(MONTH[24:])
        acct=acc[(acc.market==m)&(acc.year==2022)].pivot(index='scenario',columns='rule',values='cagr')
        dd=acc[(acc.market==m)&(acc.year==2022)].pivot(index='scenario',columns='rule',values='mdd')
        ny=(pd.Timestamp('2026-11-02')-pd.Timestamp('2022-01-03')).days/365.2425
        for r in ['E14','B_Base','Cassa']:
            perf[m,r]=(ledger.B_Path-ledger[r]).to_numpy()*58/ny
            assert abs(perf[m,r].mean()-np.log((1+acct.loc['base','B_Path'])/(1+acct.loc['base',r])))<1e-10
        for sc in acct.index:
            st.append(dict(market=m,scenario=sc,dcagr=acct.loc[sc,'B_Path']-acct.loc[sc,'E14'],
               dmdd=dd.loc[sc,'B_Path']-dd.loc[sc,'E14']))
        d=ledger.B_Path-ledger.E14
        for role in ['month','fav','other']:
            for name in sorted(a[role].unique()):
                excl=(a[role]==name).to_numpy()
                om.append(dict(market=m,role=role,id=name,n=excl.sum(),contribution=b[excl].sum(),
                    remaining_brier_adv=b[~excl].mean()))
        for y in range(2022,2027):
            ix=a.month.str.startswith(str(y)).to_numpy()
            years.append(dict(market=m,year=y,n=ix.sum(),brier_adv_base=b[ix].mean(),
                 cash=(a.path_pcash[ix]<.5).sum(),**{r:np.expm1(ledger[r].to_numpy()[ix].sum()) for r in [*MAP,'E14','Cassa']}))
        flag=(a.path_pcash<.5).to_numpy()
        rng=np.random.default_rng([31612,im,2000])
        mask=np.zeros((1000,58),bool)
        mask[np.arange(1000)[:,None],np.argsort(rng.random((1000,58)),axis=1)[:,:flag.sum()]]=True
        ret=-a.asset.to_numpy()
        stats.append(dict(market=m,cash=flag.sum(),cash_base=(a.base_pcash<.5).sum(),cash_freq=(a.cashlocal<.5).sum(),
              n_diff=np.count_nonzero(flag!=(a.base_pcash<.5).to_numpy()),
              correct=(a.cashwin[flag]==0).sum(),ties=(a.cashwin[flag]==.5).sum(),
              random_at_least=(mask@ret>=flag@ret-1e-12).sum(),delta_log_no3=d.drop(d.nlargest(3).index).sum(),
              omitted='|'.join(d.nlargest(3).index),delta_log_no1=d.drop(d.nlargest(1).index).sum()))
    result=pd.DataFrame(bands('Brier',pred)+bands('Growth',perf))
    save(result,'b_intervals');save(st,'b_stress');save(om,'b_omit');save(years,'b_yearly')
    for s in stats:
        m=s['market']
        sel=result[(result.family=='Brier')&(result.market==m)&(result.k==6)]
        t=pd.DataFrame(st).query('market==@m').set_index('scenario')
        s.update(support_ok=12<=s['cash']<=46,brier_ok=sel.estimate.min()>0,
               band_ok=sel[sel.vs!='Fair'].lo.min()>0,cagr_ok=t.loc['base','dcagr']>=.005,
               drawdown_ok=t.loc['base','dmdd']>=-.01,stress_ok=t.drop('base').dcagr.min()>=0,
               omit_ok=s['delta_log_no3']>=0)
    save(stats,'b_gates')
    print('AD03B: 54 simulations, controls checked')
if __name__=='__main__':main()
