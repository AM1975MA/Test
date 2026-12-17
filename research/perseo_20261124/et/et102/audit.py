"""Audit timing, prior fits, choices, books and diagnostic risk equality. Build the readable ledger."""
from freeze import *
import audit96
def main():
    audit96.verify()
    p=get('plans');y=get('details');a=get('accounts');mov=get('episodes')
    assert len(p)==len(y)==174 and (p.last_price<p.date).all() and (p.last_mean<p.cut).all() and (p.last_label<p.cut).all()
    assert len(get('controls'))==24 and get('controls').max_error.max()<1e-7
    assert a.why.isna().sum()==60 and a.error.max()<1e-7
    assert len(mov)==a[(a.key=='S_base')&a.why.isna()].trades.sum()
    assert len(get('bands'))==63
    assert (p.loc[p.allowed,'buy0']>p.loc[p.allowed,'sell0']).all()
    assert (p.loc[p.allowed,'n_joint']>=42).all()
    np.testing.assert_array_equal(p.S,np.where(p.allowed&(p.side==p.original),p.side,0))
    np.testing.assert_array_equal(p.M,np.where(p.allowed,p.side,0))
    np.testing.assert_allclose(p.M*p.scale,p.R)
    np.testing.assert_allclose(y[y.ok].net,(y['add']-y.loss+y.avoid-y.give+y.other-y.fee)[y.ok],atol=1.e-10,rtol=0)
    actual=[]
    for m in markets:
        fp=p[p.market==m]
        w=(fp.sigma.fillna(0)**2)
        sn=(w*fp.S.abs()).cumsum().shift(1,fill_value=0)
        sd=(w*fp.M.abs()).cumsum().shift(1,fill_value=0)
        np.testing.assert_allclose(np.sqrt((sn/sd).fillna(.5)),fp.scale,atol=1e-12,rtol=0)
        decisions=unpack('choices_'+m)
        assert len(decisions)==58*3*4
        for key,z in decisions.groupby('key'):
            f=z.merge(fp[K+['S','M','R']],on=K,validate='1:1')
            np.testing.assert_allclose(f.common,f[key.split('_')[0]])
            assert (f.choice==np.where(f.reason.eq('ok'),f.common,0)).all()
        filled=decisions[decisions.key.str.endswith('_base')].pivot(index=K,columns='key',values='shift').reset_index()
        actual.append(filled)
        nav=unpack('nav_'+m).set_index('date')
        orders=unpack('orders_'+m)
        for s in a[(a.market==m)&a.why.isna()].itertuples():
            v=nav.loc[s.start:,s.key]
            o=orders[(orders.date>=s.start)&(orders.key==s.key)]
            np.testing.assert_allclose(o.fee,1+o.notional.abs()*(.003 if s.scenario in ['cost','joint'] else .0015),rtol=0,atol=1e-8)
            assert len(o)==s.orders and abs(o.fee.sum()-s.fees)<1e-7
            assert abs((v.iat[-1]/v.iat[0])**(1/s.years)-1-s.cagr)<1.e-10 and abs(min(v/v.cummax()-1)-s.maxdd)<1.e-12
            log=get('months').query('key==@s.key and market==@m').log
            assert len(log)==58 and abs(log.sum()-s.log)<1.e-12
            annual=get('annual').query('key==@s.key and market==@m')
            assert abs((annual.ret+1).prod()-v.iat[-1]/v.iat[0])<1e-11
        syn=get('synthetic');mo=get('months')
        u=mo[(mo.market==m)&mo.key.eq('UNICA_base')].set_index('month').ret
        for mode,d in syn[syn.market==m].groupby('mode'):
            ref=u if mode=='active' else 0
            d=d.set_index('month')
            assert abs((d.S-ref).std()-(d.M-ref).std())<1.e-12
    y=y.merge(pd.concat(actual),on=K,validate='1:1')
    def pc(z):return (z*100).round(4)
    def bp(z):return (z*10000).round(3)
    v=pd.DataFrame(dict(paniere=y.market,piano=y.date,rinnovo=y.end,stato=y.status,valutabile=y.ok,
       fondo_piu_pesato=y.buy,fondo_meno_pesato=y.sell,peso_iniziale_maggiore_pct=pc(y.buy0),
       peso_iniziale_minore_pct=pc(y.sell0),previsione_pb=bp(y.model.where(y.allowed)),media_precedente_pb=bp(y.hist_mean),
       costo_previsto_pb=bp(y.cost.where(y.allowed)),margine_sopra_soglia_pb=bp(y.margin.where(y.allowed)),
       decisione=np.select([~y.allowed,y.S.ne(0)],['escluso','rinforza'],'mantieni'),
       aumento_S_punti=pc(y.S_base),aumento_M_punti=pc(y.M_base),aumento_R_punti=pc(y.R_base),
       rischio_stimato_M_pct=pc(y.sigma.where(y.allowed)),beneficio_ricevente_pb=bp((y['add']-y.loss).where(y.ok)),
       perdita_evitata_sul_cedente_pb=bp(y.avoid.where(y.ok)),rialzo_sacrificato_pb=bp(y.give.where(y.ok)),
       altri_pb=bp(y.other.where(y.ok)),costo_incrementale_pb=bp(y.fee.where(y.ok)),
       netto_rinforzo_pb=bp(y.net.where(y.ok)),netto_selettivo_pb=bp((y.net*y.S.abs()).where(y.ok)),
       vantaggio_selettivo_su_meccanico_pb=bp((y.net*(y.S.abs()-1)).where(y.ok))))
    v.to_csv(O/'decisioni.csv',index=False,float_format='%.8g')
    print('OK',len(a),'accounts',len(mov),'S actions',mov.changed.sum(),'changed order streams')
if __name__=='__main__':main()
