"""Reconcile the decision layers. The leave-one-out effect includes the entire subsequent path."""
from forecast import *
def verify():
    e=read('events');d=read('decisions');u=e.dropna(subset=['net'])
    a=read('accounts');f=read('forecast_metrics');bt=read('bands')
    assert len(e)==154 and len(u)==146 and len(a[a.omit.isna()])==60
    assert (d.sym_go==((d.sym_est*d.weight-d.cost>1e-12)&(d.useful_new>d.useful_old))).all()
    assert (d.adj_go==(d.adj_est*d.weight-d.cost>1e-12)).all()
    assert d.set_index(K).index.is_unique and e.set_index(K).index.is_unique
    assert u.tail_new.sum()==34 and u.good.sum()==28 and (u.good*(~u.pair_go)).sum()==27
    assert u.tail_new[u.pair_go].sum()==1 and u.pair_go.sum()==6
    assert np.allclose(u.lift,u.lift_new+u.lift_old)
    checks=[];bridge=[];effects=[];by_month=unpack('months')
    for m in M:
        sub=e[e.market==m];g=sub.dropna(subset=['net'])
        # Independent reconstruction of the selection adjustment, using only eligible rows.
        for r in sub.itertuples():
            past=g[g.end<r.cut]
            assert len(past)==r.n_selected
            assert abs((past.spread-past.estimate).sum()/(12+len(past))-r.shift)<1e-12
            assert r.last<r.cut<=r.date and r.latest<r.date
        v=read('policies').query("sample=='full' and market==@m")
        assert np.allclose(v.regret+v.net,g.net.clip(lower=0).sum())
        assert np.allclose(v.net,v.won+v.lost)
        assert np.allclose(v.selected_strong,v.selected_if_keep+v.added_strong-v.lost_strong)
        assert np.allclose(v.caught_useful,v.returned-v.given_back+g.good[g.pair_go].sum())
        assert np.allclose(v.correct_changes+v.bad_changes,v.go)
        assert read('equal_activity').query('market==@m').go.eq(g.sym_go.sum()).all()
        nav=unpack('nav_'+m).set_index('date')
        orders=unpack('orders_'+m)
        actions=unpack('actions_'+m)
        months=by_month[by_month.market==m]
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
            if r.rule in MOD:
                t=actions[actions.key==r.key];go=t[t.action!=0]
                assert len(t)==58 and len(go)==r.decisions
                check=go.merge(sub[['date',r.rule+'_gross',r.rule+'_go']],on='date',validate='1:1')
                assert len(check)==len(go) and check[r.rule+'_go'].all()
                assert np.allclose(check.net,check[r.rule+'_gross']-check.challenger_cost)
        aa=a[(a.market==m)&a.rule.eq('sym')&a.omit.isna()]
        base=aa[aa.scenario=='base'].iloc[0]
        per=bt.query("market==@m and block==6 and test==110").set_index('contrast')
        for k in ['UNICA','F7']:
            other=a.query("market==@m and scenario=='base' and rule==@k and omit.isna()").iloc[0]
            assert abs(per.loc[k,'value']-(base.log-other.log)/base.years)<1e-11
        drop=a[(a.market==m)&a.why.eq('one')]
        assert len(drop)==base.decisions
        table=actions[actions.key=='sym_base'].set_index('date')
        for r in sub.itertuples():
            row=table.loc[r.date]
            effect=np.nan
            if row.action:
                # Match activation in the fill tape to an observed nonzero quantity, including carry.
                trades=orders[(orders.key=='sym_base')&(orders.ticker==r.challenger)]
                val=(trades.notional/trades.price).groupby(trades.date).sum()
                qty=val.reindex(nav.index,fill_value=0.).cumsum()
                days=(qty.index>=r.scheduled)&(qty.index<r.effective_end)
                assert (qty[days]>1.e-7).sum()==r.active_days
                eff=drop[drop.omit==r.date]
                assert len(eff)==1
                effect=100*(base.cagr-eff.cagr.iloc[0])
            effects.append(dict(market=m,date=r.date,reprice=row.challenger_cost,
                   margin_repriced=r.sym_gross-row.challenger_cost,effect_cagr_pp=effect,
                   initial_exposure=r.open_weight>1e-8,ever_active=r.active_days>0))
        for p,flag in [('pair',g.pair_go),('sym',g.sym_go),('d2_authorized',g.action_d2.ne(0)),('active',g.active_days>0)]:
            hot=g.tail_new;held=g.tail_old
            bridge.append(dict(market=m,rule=p,n=len(g),hot=hot.sum(),old=held.sum(),
              both=(hot&held).sum(),either=(hot|held).sum(),accepted=flag.sum(),captured=(hot&flag).sum(),
              useful=g.good[flag].sum(),recovered=g.good[flag&~g.pair_go].sum(),
              new_only=(flag&hot&~held).sum(),old_only=(flag&~hot&held).sum(),
              selected=(flag&hot|~flag&held).sum(),harmful=(flag&(g.net<0)).sum(),
              sum_big_gains=g.net[flag&(g.net>=.05)].sum(),sum_big_losses=g.net[flag&(g.net<=-.05)].sum()))
        checks.append(dict(market=m,accounts=(a.market==m).sum(),orders=base.orders,max_nav_error=a[a.market==m].err.max(),
                     coverage=len(g),missing=len(sub)-len(g),signals=sub.sym_go.sum(),executions=base.decisions,
                     enough=base.decisions>=10,beats_unica=base.delta_cagr_UNICA>=.50,
                     passes_stress=(aa[aa.scenario!='base'].delta_cagr_UNICA>=-1.e-10).all(),
                     maxdd_ok=(aa.delta_maxdd_UNICA>=-1).all(),beats_f7=base.delta_cagr_F7>=-1e-10,
                     robust_loo=drop.delta_cagr_UNICA.min()>0,
                     log_ex3=per.loc['UNICA','without_best3']>1.e-12,
                     forecast_pass=(bt.query('market==@m and block==6 and test==108').value>0).all(),
                     decision_pass=(bt.query('market==@m and block==6 and test==109').value>0).all(),
                     economic_lower_positive=per.loc['UNICA','lo']>0))
    write(checks,'audit');write(bridge,'bridge');write(effects,'effects')
    e=e.merge(pd.DataFrame(effects),on=K,validate='1:1')
    e['strong_status']=np.select([e.net.isna(),e.good.eq(1),e.tail_new],['Non misurabile','Forte e conveniente','Forte ma sconveniente'],default='Sotto soglia')
    e['d2']=np.select([~e.sym_go,e.action_d2.eq(0),e.active_days.eq(0),e.initial_exposure],
        ['Mantieni','Cambio bloccato','Nessuna esposizione','Esposto in apertura'],default='Esposto in seguito')
    reader=e[['market','date','end','old','challenger','weight','old_ret','new_ret','median','strong_status','net',
              'pair_go','adj_go','sym_go','useful_new','useful_old','sym_gross','cost','sym_net','reprice','d2','active_days',
              'native_end','native_net','effect_cagr_pp']].copy()
    for col in ['weight','old_ret','new_ret','median','net','useful_new','useful_old','sym_gross','cost','sym_net','reprice','native_net']:
        reader[col]=100*reader[col]
    for col in ['pair_go','adj_go','sym_go']:reader[col]=reader[col].map({True:'Cambia',False:'Mantieni'})
    reader.columns=['Paniere','Piano','Fine mensile','Titolare','Sfidante','Peso %','Titolare %','Sfidante %','Mediana %',
      'Esito sfidante','Cambio netto mensile pp','ET105','A calibrata','B simmetrica','Prob. forte superiore sfidante %',
      'Prob. forte superiore titolare %','B lordo pesato pp','Costo previsto pp','Margine B previsto pp','Costo ricalcolato pp',
      'Percorso B','Sedute in posizione','Fine F7','Netto fino a F7 pp','CAGR B meno CAGR omettendo il cambio pp']
    reader.to_csv(H/'Perseo_ET108-110_decisioni.csv',sep=';',decimal=',',float_format='%.6f',index=False,encoding='utf-8-sig')
    print(pd.DataFrame(checks).to_string(index=False))
if __name__=='__main__':verify()
