"""Internal cross-checks, decomposition of the frozen forecast, and reader's ledger."""
from pair import *
def verify():
    e=read('events');d=read('decisions');u=e.dropna(subset=['net'])
    a=read('accounts');f=read('accuracy');bt=read('bands')
    assert len(e)==154 and len(u)==146 and len(a[a.omit.isna()])==84
    assert (d.pair_go==(d.estimate*d.weight-d.cost>1e-12)).all()
    assert d.set_index(K).index.is_unique and e.set_index(K).index.is_unique
    c=read('coefficients').set_index(['market','cut'])
    rows=[]
    for r in d.itertuples():
        t=c.loc[r.market,r.cut]
        assert t['last']<r.cut<=r.date and t.months>=12
        z1={x: (max(-4,min(4,(getattr(r,x)-t['mu_'+x])/t['std_'+x]))-t['adj_'+x])*t['beta_'+x] for x in X}
        assert abs(r.estimate-r.role-sum(z1.values()))<1e-13
        rows.append(dict(market=r.market,date=r.date,**z1,role=r.role,adjustment=r.estimate-r.role,
                         clearance=r.pair_net/r.weight))
    write(rows,'decomposition')
    assert (e.pair_go&~e.status.eq('ok')).sum()==0
    e['up']=e.estimate>e.role
    e['adjustment']=e.estimate-e.role
    missing=e[e.net.isna()]
    # Descriptive, conditional on realized events. No rule is refitted or replayed here.
    details=[];checks=[]
    for m in M:
        sub=e[e.market==m];g=sub.dropna(subset=['net'])
        rej=g[~g.pair_go]
        for name,w in [('rejected',rej),('missed',rej[rej.net>0]),('avoided',rej[rej.net<0]),
                       ('strong_rejected',rej[rej.tail_new]),('strong_missed',rej[rej.tail_new&(rej.net>0)]),
                       ('strong_total',g[g.tail_new]),('since_2024',g[g.month>='2024']),
                       ('accepted',g[g.pair_go]),('missing_outcome',sub[sub.net.isna()])]:
            details.append(dict(market=m,sample=name,n=len(w),positive_adjustment=w.up.sum(),adopted=w.pair_go.sum(),
                 better=w.net.gt(0).sum(),old_mean=w.role.mean(),adjustment=w.adjustment.mean(),
                 estimate=w.estimate.mean(),realized=w.spread.mean(),sum_net=w.net.sum(min_count=1),
                 profit=w.net.clip(lower=0).sum(min_count=1),loss=w.net.clip(upper=0).sum(min_count=1)))
        # Check that all gate controls use exactly the ET83B flags.
        obs=previous('et83/out/observed_swap').set_index('market').loc[m]
        assert abs(g.gain_b.mean()*100-obs.new_gain_pp)<1e-10
        assert (g.gate!=g.b_go).sum()==obs.changes
        v=read('actions').query("sample=='full' and market==@m")
        assert np.allclose(v.regret+v.sum_net,g.net.clip(lower=0).sum())
        assert np.allclose(v['mean']+v.mean_cost,v.sum_gross/len(g))
        assert np.allclose(v.regret,v.sacrificed-v.lost)
        assert np.allclose(v.missed+v.wins,g.net.gt(0).sum())
        assert np.allclose(v.protected+v.losses,g.net.lt(0).sum())
        adj=f.query("sample=='full' and market==@m").set_index('model')
        for k in ['zero','role']:
            assert abs(adj.loc[k,'mse']-adj.loc['pair','mse']-g['mse_'+k].mean())<1.e-13
        nav=unpack('nav_'+m).set_index('date')
        orders=unpack('orders_'+m)
        actions=unpack('actions_'+m)
        months=read('months').query('market==@m')
        for r in a[a.market==m].itertuples():
            n=nav[r.key].loc[r.start:r.end]
            assert n.index.is_monotonic_increasing and n.index.is_unique and (n>0).all()
            assert abs((n/n.cummax()-1).min()-r.maxdd)<1e-12
            assert abs((n.iloc[-1]/n.iloc[0])**(1/r.years)-1-r.cagr)<1.e-12
            assert abs(n.iloc[-1]-r.final)<1e-7 and abs(n.iloc[0]-r.initial)<1e-7
            mon=months[months.key==r.key]
            assert len(mon)==58 and abs(mon.log.sum()-r.log)<1.e-11
            o=orders[(orders.key==r.key)&(orders.date>=r.start)]
            assert len(o)==r.orders and abs(o.fee.sum()-r.fees)<1e-7
            bps=30 if r.scenario in ['joint','cost'] else 15
            assert np.allclose(o.fee,1+o.notional.abs()*bps/1.e4,atol=1.e-8,rtol=0.)
            if r.rule=='pair':
                t=actions[actions.key==r.key];go=t[t.action!=0]
                assert len(t)==58 and len(go)==r.decisions
                check=go.merge(sub[['date','pair_gross','pair_go']],on='date',validate='1:1')
                assert len(check)==len(go) and check.pair_go.all()
                assert np.allclose(check.net,check.pair_gross-check.challenger_cost)
        aa=a[(a.market==m)&a.rule.eq('pair')&a.omit.isna()]
        base=aa[aa.scenario=='base'].iloc[0]
        per=bt.query("market==@m and block==6 and test==107").set_index('contrast')
        for k in ['UNICA','F7']:
            other=a.query("market==@m and scenario=='base' and rule==@k and omit.isna()").iloc[0]
            assert abs(per.loc[k,'value']-(base.log-other.log)/base.years)<1e-11
        drop=a[(a.market==m)&a.why.eq('one')]
        assert len(drop)==base.decisions
        checks.append(dict(market=m,accounts=(a.market==m).sum(),orders=base.orders,max_nav_error=a[a.market==m].err.max(),
                     coverage=len(g),no_forecast=sub.estimate.isna().sum(),missing=len(sub)-len(g),
                     enough_changes=base.decisions>=10,beats_unica=base.delta_cagr_UNICA>=.50,
                     passes_stress=(aa[aa.scenario!='base'].delta_cagr_UNICA>=-1.e-10).all(),
                     maxdd_ok=(aa.delta_maxdd_UNICA>=-1).all(),beats_f7=base.delta_cagr_F7>=-1e-10,
                     robust_loo=(drop.delta_cagr_UNICA.min()>0 if len(drop) else None),
                     log_ex3=per.loc['UNICA','without_best3']>1.e-12,
                     forecast_pass=(bt.query('market==@m and block==6 and test==105').lo>0).all(),
                     decision_pass=(bt.query('market==@m and block==6 and test==106').lo>0).all(),
                     economic_lower_positive=per.loc['UNICA','lo']>0))
    write(checks,'audit');write(details,'tails')
    reader=e[['market','date','end','old','challenger','weight','cost','role','adjustment','estimate','pair_net',
              'pair_go','b_go','prior_go','status','old_ret','new_ret','median','net','native_end','native_net']].copy()
    reader['strong']=np.where(e.net.isna(),'',np.where(e.tail_new,'Sì','No'))
    for col in ['weight','cost','role','adjustment','estimate','pair_net','old_ret','new_ret','median','net','native_net']:
        reader[col]=100*reader[col]
    reader['status']=reader.status.map({'ok':'Valido','coverage':'Copertura insufficiente','incomplete_universe':'Paniere incompleto','no_end':'Estremo finale assente'})
    for col in ['pair_go','b_go','prior_go']:reader[col]=reader[col].map({True:'Cambia',False:'Mantieni'})
    reader.columns=['Paniere','Data','Fine mensile','Titolare','Sfidante','Peso %','Costo incrementale pp',
             'Media di ruolo pp','Correzione pp','Differenziale previsto pp','Margine netto previsto pp',
             'ET105','ET83B','ET99 originario','Esito','Titolare %','Sfidante %','Mediana %','Cambio netto mensile pp',
             'Fine piano F7','Cambio netto fino a F7 pp','Sfidante almeno 5 pp sopra mediana']
    reader.to_csv(H/'Perseo_ET105-107_decisioni.csv',sep=';',decimal=',',float_format='%.6f',index=False,encoding='utf-8-sig')
    print(pd.DataFrame(checks).to_string(index=False))
if __name__=='__main__':verify()
