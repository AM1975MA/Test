"""Reconstruct scores, weights, trade quantities and performance on the exported tapes."""
from inputs111 import *
def verify():
    e=read('events');d=read('decisions');u=e.dropna(subset=['net'])
    a=read('accounts');bt=read('bands');c=read('controls');cal=read('calendar')
    assert len(e)==154 and len(u)==146 and len(a[a.omit.isna()])==96 and len(a)==142
    assert len(cal)==174 and not cal.loc[~cal.eligible,MOD].values.any()
    assert len(c)==48 and c.nav_error.max()<2e-6 and len(bt)==90 and bt.infer.all()
    assert d.set_index(K).index.is_unique and e.set_index(K).index.is_unique and d.available.all()
    assert (d['last']<d.cut).all() and (d.cut<=d.date).all() and (d.latest<d.date).all()
    assert abs(d.cost4-d.check_full).max()<1e-10 and (abs(d.cost4-d.cost)>1e-10).sum()==13
    assert np.allclose(d.loss,d.ceded+d.residual) and np.allclose(d.severity*d.p_loss,d.loss)
    assert np.allclose(u.spread,u.real_gain-u.real_loss) and np.allclose(u.real_ceded,np.minimum(u.real_loss,u.real_old_up))
    assert np.allclose(u.net,u.weight*(u.new_ret-u.old_ret)-u.cost)
    assert np.allclose(u.net_dynamic,u.dynamic*u.gross-u.paid_dynamic)
    assert u.tail_new.sum()==34 and u.good.sum()==28 and (u.good*(~u.pair_go)).sum()==27
    assert (u.good.eq(1)==(u.tail_new&(u.gross>u.cost4))).all()
    assert u.tail_new[u.pair_go].sum()==1 and u.pair_go.sum()==6
    reasons=[]
    for r in e.itertuples():
        y=[f*r.weight*(r.gain-r.loss)-getattr(r,'cost'+str(i)) for i,f in enumerate(FR)]
        s=[p-10*(f*r.weight)**2*r.loss2 for p,f in zip(y,FR)]
        assert all(abs(v-getattr(r,'score'+str(i)))<1e-13 for i,v in enumerate(s))
        assert FR[next(i for i,v in enumerate(s) if v>=max(s)-1e-12)]==r.dynamic
        reasons.append('Ingresso' if r.dynamic else 'Differenziale non positivo' if r.spread_hat<=0 else
            'Costi' if max(y)<=1e-12 else 'Penalità di rischio')
    e['reason']=reasons
    e['strong_status']=np.select([e.net.isna(),e.good.eq(1),e.tail_new],['Non misurabile','Forte e conveniente','Forte ma sconveniente'],default='Sotto soglia')
    e['again']=(e.good==1)&~e.pair_go
    e['slot']=e.weight*e.dynamic
    e['fresh']=e.gross-e.cost4
    e['retained']=e.dynamic*e.gross-e.paid_dynamic
    assert e.loc[e.again & (e.dynamic>0),'dynamic'].sum()==5.25
    write(e.loc[e.tail_new&e.net.notna(),K+['old','challenger','good','pair_go','dynamic','reason','spread_hat','weight','slot',
           'p_strong','old_ret','new_ret','fresh','retained','active_days','mean_weight','effect_pp']],'strong34')
    checks=[];bridge=[];by_month=unpack('months')
    for m in M:
        sub=e[e.market==m];g=sub.dropna(subset=['net'])
        v=read('policies').query("sample=='full' and market==@m")
        assert np.allclose(v.sum_net,v.won+v.lost) and np.allclose(v.sum_net,v.gross-v.paid)
        assert np.allclose(v.strong_in_slot,v.old_strong_if_keep+v.strong_units-v.strong_old_cut_units)
        for why,h in g.groupby('reason'):
            good=h[h.again]
            bridge.append(dict(market=m,reason=why,n=len(h),strong=h.tail_new.sum(),useful=h.good.sum(),
                     denied_ET105=len(good),units=good.dynamic.sum(),potential=good.fresh.sum(),
                     captured=good.retained.sum(),losers_full=(h.fresh<0).sum(),losses_full=h.fresh.clip(upper=0).sum()))
        nav=unpack('nav_'+m).set_index('date')
        orders=unpack('orders_'+m);actions=unpack('actions_'+m)
        months=by_month[by_month.market==m]
        for r in a[a.market==m].itertuples():
            n=nav[r.key].loc[r.start:r.end]
            assert n.index.is_monotonic_increasing and n.index.is_unique and (n>0).all()
            assert abs((n/n.cummax()-1).min()-r.maxdd)<1e-12
            assert abs((n.iloc[-1]/n.iloc[0])**(1/r.years)-1-r.cagr)<1.e-12
            assert abs(n.iloc[-1]-r.final)<1e-7 and abs(n.iloc[0]-r.initial)<1e-7
            mon=months[months.key==r.key]
            assert len(mon)==58 and abs(mon.log.sum()-r.log)<1.e-11
            assert np.allclose(mon.log,np.diff(np.log(n.groupby(n.index.str[:7]).first())),atol=1.e-12,rtol=0.)
            all_o=orders[orders.key==r.key].copy()
            o=all_o[all_o.date>=r.start]
            assert len(o)==r.orders and abs(o.fee.sum()-r.fees)<1e-7
            bps=30 if r.scenario in ['joint','cost'] else 15
            assert np.allclose(o.fee,1+o.notional.abs()*bps/1.e4,atol=1.e-8,rtol=0.)
            all_o['qty']=all_o.notional/all_o.price
            pos=all_o.groupby(['date','ticker']).qty.sum().unstack(fill_value=0.).reindex(nav.index,fill_value=0.).cumsum()
            assert pos.values.min()>-1.e-7
            counts=(pos.loc[r.start:r.end]>1e-7).sum(1)
            assert counts.max()==r.max_positions and (counts==3).sum()==r.days3 and r.max_positions<=3
            if r.rule in MOD+['sym']:
                t=actions[actions.key==r.key];go=t[t.action!=0]
                assert len(t)==58 and len(go)==r.decisions
                if r.rule in MOD:
                    want=t.date.map(sub.set_index('date')[r.rule]).fillna(0.).mask(t.omitted,0.)
                    assert np.allclose(t.fraction,want) and t.fraction.gt(0).equals(t.action.ne(0))
                for row in go.itertuples():
                    block=pos[(pos.index>=row.scheduled)&(pos.index<row.until)]
                    new=block.get(row.challenger,pd.Series(0.,index=block.index))>1.e-7
                    old=block.get(row.old,pd.Series(0.,index=block.index))>1.e-7
                    assert new.sum()==row.active_days and (new&old).sum()==row.together_days
        aa=a[(a.market==m)&a.rule.eq('dynamic')&a.omit.isna()]
        base=aa[aa.scenario=='base'].iloc[0]
        per=bt.query("market==@m and block==6 and test==113").set_index('contrast')
        for k in ['UNICA','F7','half','full']:
            other=a.query("market==@m and scenario=='base' and rule==@k and omit.isna()").iloc[0]
            assert abs(per.loc[k,'value']-(base.log-other.log)/base.years)<1e-11
        drop=a[(a.market==m)&a.why.eq('one')]
        assert len(drop)==base.decisions==base.activated and base.together==base.partial
        chosen=sub[sub.dynamic>0]
        assert set(drop.omit)==set(chosen.date)
        assert np.allclose(chosen.effect_pp,100*(base.cagr-chosen.date.map(drop.set_index('omit').cagr)))
        best=a[(a.market==m)&a.why.eq('best3')].iloc[0]
        assert set(best.omit.split('|'))==set(chosen.nlargest(3,'effect_pp').date)
        checks.append(dict(market=m,accounts=(a.market==m).sum(),orders=base.orders,max_nav_error=a[a.market==m].err.max(),
                     coverage=len(g),missing=len(sub)-len(g),executions=base.decisions,
                     enough=base.decisions>=10,beats_unica=base.delta_cagr_UNICA>=.50,
                     passes_stress=(aa[aa.scenario!='base'].delta_cagr_UNICA>=-1.e-10).all(),
                     maxdd_ok=(aa.delta_maxdd_UNICA>=-1).all(),beats_f7=base.delta_cagr_F7>=-1e-10,
                     robust_loo=drop.delta_cagr_UNICA.min()>0,drop3_delta=best.delta_cagr_UNICA,
                     log_ex3=per.loc['UNICA','without_best3']>1.e-12,
                     forecast_pass=(bt.query('market==@m and block==6 and test==111').value>0).all(),
                     decision_pass=(bt.query('market==@m and block==6 and test==112').value>0).all(),
                     economic_lower_positive=per.loc['UNICA','lo']>0))
    write(checks,'audit');write(bridge,'bridge')
    reader=e[['market','date','end','old','challenger','strong_status','pair_go','sym_go','reason',
      'weight','dynamic','slot','up','loss','ceded','severity','spread_hat','p_strong','p_bad',
      'paid_dynamic','new_ret','old_ret','median','fresh','net_dynamic','net_half','net_full',
      'native_end','native_dynamic','active_days','together_days','mean_weight','effect_pp']].copy()
    for col in list(reader.columns[9:26])+['native_dynamic','mean_weight']:
        reader[col]=100*reader[col]
    for col in ['pair_go','sym_go']:reader[col]=reader[col].map({True:'Cambia',False:'Mantieni'})
    reader.columns=['Paniere','Piano','Fine mensile','Titolare','Sfidante','Esito sfidante','ET105','B prima del ricalcolo',
       'Decisione o motivo dello scarto','Peso titolare %','Quota trasferita %','Peso sfidante obiettivo %',
       'Rialzo positivo sulla mediana stimato pp','Perdita relativa attesa pp','Di cui rinuncia al titolare pp',
       'Gravità se si sbaglia pp','Differenziale atteso pp','Probabilità di forte rialzo %','Probabilità di perdere almeno 5 pp %',
       'Costo incrementale previsto pp','Sfidante %','Titolare %','Mediana %','Saldo se cambio intero sempre pp',
       'Saldo dinamico pp','Saldo 50% stesse date pp','Saldo 100% stesse date pp','Fine F7','Saldo dinamico fino a F7 pp',
       'Sedute con sfidante','Sedute insieme','Peso medio effettivo sfidante %','CAGR dinamico meno CAGR omettendo il cambio pp']
    reader.to_csv(H/'Perseo_ET111-113_decisioni.csv',sep=';',decimal=',',float_format='%.6f',index=False,encoding='utf-8-sig')
    print(pd.DataFrame(checks).to_string(index=False))
if __name__=='__main__':verify()
