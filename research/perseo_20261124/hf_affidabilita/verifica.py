"""Cross-check exported results using only the derived tables."""
from previsioni import M, SIGNALS, np, pd
from publish import manifest

def load(file):
    return pd.read_csv('results/'+file, float_precision='round_trip')

def test():
    f=load('fit_first.csv')
    g=load('fit_second.csv')
    assert len(f)==23 and len(g)==20
    assert (f.latest<f.cut).all() and (g.latest<g.cut).all()
    g=g[g.active]
    assert len(g)==18 and g.quarter.iloc[0]=='2022Q3'
    assert f[M].min().min()>=12 and g[M+['weighted_'+x for x in M]].min().min()>=12
    assert g[['date_orth','line_orth']].max().max()<1.e-10
    dates=load('segnali.csv')
    assert len(dates)==174 and not dates.loc[dates.date<'2022-07',SIGNALS[2:]].any().any()
    assert dates[SIGNALS].sum().sum()==len(load('conto_omissioni.csv'))==212
    for name,num,col,tol in [('prefissi',46,'max_diff',1.e-12),('conto_prefissi',126,'error',1.e-7),
                             ('conto_parita',24,'nav_error',1.e-7),('parita',36,'max_nav',1.e-7),
                             ('B_sottoinsiemi',100,'max_nav_error',1.e-7)]:
        table=load(name+'.csv')
        assert len(table)==num and table[col].abs().max()<tol
    rec=load('conto_riconciliazione.csv')
    assert len(rec)==96 and rec.max_positions.max()<=2
    assert rec[['blocked','stale','volume_flag','low_absent','low_above_open']].sum().tolist()==[98,832,96,96,16]
    assert rec[['max_nav','max_quantity','max_native','max_cash']].abs().max().max()<1.e-7
    for name,n in [('principale',84),('B_principale',12)]:
        s=load(name+'.csv')
        assert len(s)==n and s.n.eq(45).all()
        np.testing.assert_allclose(s.gain,s.estimate,atol=1.e-12)
    c=load('criteri.csv')
    assert not c.groupby(['target','arm']).passes.sum().ge(2).any()
    assert not load('conto_criteri.csv').pass_all.any()
    sub=load('B_sottoinsiemi.csv')
    events=load('B_contributi.csv')
    contrasts=load('conto_confronti.csv')
    for row in load('B_sintesi_pesi.csv').itertuples():
        s=sub[sub.market.eq(row.market)].sort_values('mask')
        e=events[events.market.eq(row.market)]
        b=contrasts.query('market==@row.market and arm=="pari_toto" and ref=="pari_price"')
        assert len(e)==row.n==b.signals_differ.item() and list(s['mask'])==list(range(2**row.n))
        np.testing.assert_allclose([s.cagr.iloc[0],s.cagr.iloc[-1],e.shapley.sum(),row.delta],
                                   [row.price,row.toto,b.delta.item(),b.delta.item()],atol=1.e-12,rtol=0.)
    for kind,n in [('nav',166464),('eseguiti',49090)]:
        assert sum(len(load('conto_'+kind+'_'+m+'.csv.xz')) for m in M)==n
    print('HF03 and HF03B checks passed.')

if __name__=='__main__':
    test()
    manifest()
