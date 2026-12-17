"""Cross-check accounts, labels and cash attribution from separate saved columns."""
from lock import *
a=get('accounts');d=get('decisions');e=get('intervals')
assert len(a)==84 and len(get('controls'))==48 and len(e)==90
assert len(d)==174 and (d.train_end<d.cut).all() and (d.last_label<d.cut).all()
s=d[d.S!=0]
np.testing.assert_allclose(s.D.abs(),1/(1+s.sigma/s.margin/np.sqrt(12)))
assert (d[d.S==0][['P','H','D']]==0).all().all()
raw=read(102,'decisioni.csv')
r=d.merge(raw.rename(columns={'paniere':'market','piano':'date'}),on=K,validate='1:1')
np.testing.assert_allclose(r.delta[r.ok].round(3),r.vantaggio_selettivo_su_meccanico_pb[r.ok],atol=1.e-6)
mth=get('months')
audit=[]
for m in markets:
    v=read(114,'nav_'+m+'.csv.gz').set_index('date').loc['2022':]
    orders=read(114,'orders_'+m+'.csv.gz')
    assert (v>0).all().all()
    for row in a[a.market==m].itertuples():
        f=orders[(orders.key==row.key)&(orders.date>='2022')]
        w=v[row.key]
        z=mth[(mth.market==m)&(mth.key==row.key)]
        growth=(w.iloc[-1]/w.iloc[0])**(365.2425/(pd.Timestamp(w.index[-1])-pd.Timestamp(w.index[0])).days)-1
        dd=(w.values/np.maximum.accumulate(w.values)).min()-1
        err=max(abs(growth-row.cagr),abs(dd-row.maxdd),abs(np.prod(1+z.ret)-w.iloc[-1]/w.iloc[0]))
        assert err<1.e-10 and len(f)==row.orders and abs(f.fee.sum()-row.fees)<1.e-7
        audit.append(dict(market=m,key=row.key,orders=len(f),max_error=err))
    q=d[(d.market==m)&d.eligible_month]
    b=get('probabilities').query('market==@m and group=="all" and method=="cal"').iloc[0]
    assert abs(b.brier-np.mean((q.cal_up-(q.gap>=.05).astype(float))**2))<1.e-12
    j=q[q.up==1].cal_up.values[:,None]-q[q.up==0].cal_up.values
    assert abs(b.auc-((j>0).mean()+.5*(j==0).mean()))<1e-12
put(audit,'audit')
x=pd.DataFrame(dict(paniere=d.market,piano=d.date,etf_da_aumentare=d.buy,etf_da_ridurre=d.sell,
    idoneo=d.allowed,rinforzo_scelto=d['take'],quota_congiunta_trasferita_pct=d.chosen_pct_pair,
    probabilita_rialzo_forte_pct=100*d.cal_up,osservato_forte=d.up.where(d.eligible_month),
    rinnovo=d.end,beneficio_previsto_pb=d.pred_add*1e4,rialzo_sacrificato_previsto_pb=d.pred_give*1e4,
    beneficio_pb=d['add']*1e4,perdita_ricevente_pb=d.loss*1e4,rialzo_sacrificato_pb=d.give*1e4,
    perdita_evitata_pb=d.avoid*1e4,costo_incrementale_pb=d.fee*1e4,netto_rinforzo_pieno_pb=d.net*1e4,
    vantaggio_scelta_su_sistematico_pb=d.delta))
x.to_csv(O/'decisioni.csv',index=False,sep=';',decimal=',',float_format='%.6f')
print('OK',len(audit),'accounts',len(x),'plans')
