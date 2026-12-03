"""Verifiche dei cataloghi e della correzione della selezione. Non calcola rendimenti."""
import pandas as pd
from cataloghi import HERE,OUT,save
from panieri import Panieri
from omologhi import HOMOLOGUES


def main():
    policy=Panieri()
    published=pd.read_csv(HERE/'fonti/tr_italia_isin.csv')
    plans=pd.read_csv(OUT/'selezione_regionale.csv',parse_dates=['date','known'])
    orders=pd.read_csv(OUT/'audit_acquisti.csv.gz',parse_dates=['date','rotazione'])
    lookup=pd.read_csv(HERE/'fonti/nuovi_usa_ohlc.csv',parse_dates=['date'])
    assert not lookup.duplicated(['ticker','date']).any() and (lookup[['open','close']]>0).all().all()
    assert lookup.groupby('ticker').size().eq(489).all()
    assert published['isin'].is_unique
    tr=policy.universo('TR')
    assert set(tr.index)<=set(published['isin'])
    assert tr.world_opportunity.sum()==8
    for m,drop in {'USA':['TUR','SOXX','QQQ','GDX','SMH'],
                   'EU':['SXR8.DE','VVSM.DE','IUSQ.DE','QDVE.DE'],
                   'TR':['LU1377382103','LU2244387887']}.items():
        for ticker in drop:
            try: policy.verifica_ordini(m,[ticker])
            except ValueError: pass
            else: raise AssertionError((m,ticker))
    for market, symbols in [('USA',['KBE','KIE','XSD','GLD','USO','UNG']),
                            ('EU',['EXV1.DE','EXH5.DE','EXSA.DE','XAD5.DE','OD7F.DE','OD7L.DE']),
                            ('TR',['LU1834983477','LU1834987973','IE00BK5BQT80','LU1900067601'])]:
        policy.verifica_ordini(market,symbols)
    try: policy.verifica_ordini('TR',['IE00BK5BQT80'],negoziabili=set())
    except ValueError: pass
    else: raise AssertionError('Blocco del broker non applicato')
    # Il filtro precede il ranking, anche per nuovi candidati con punteggio.
    day = pd.Timestamp('2026-11-02')
    for market, symbols in [('USA', ['TUR','KIE','KBE']),
                            ('EU', ['SXR8.DE','EXH5.DE','EXV1.DE']),
                            ('TR', ['LU1377382103','IE00B6R52259','LU1834987973'])]:
        example = pd.DataFrame({'rank':[1,2,3], 'score':[3.,2.,1.], 'eligible':True,
                                'family':symbols, 'cluster':[1,2,3],
                                'known':day-pd.Timedelta(days=1)}, index=symbols)
        assert policy.nuova_selezione(market, example, day)[0] == symbols[1:]
        example.loc[symbols[1],'known'] = day
        try: policy.nuova_selezione(market, example, day)
        except ValueError: pass
        else: raise AssertionError('Punteggio futuro ammesso')

    world = tr[tr.world_opportunity]
    # Per ogni classe verificare anche la copertura e la selezione effettiva.
    rank_files = sorted((HERE.parent/'u76/results/TR').glob('CANDIDATI_[0-9][0-9][0-9][0-9].csv.gz'))
    ranks = pd.concat([pd.read_csv(path, usecols=['ticker','rank','date','eligible'])
                       for path in rank_files], ignore_index=True)
    regional = plans[plans.market.eq('TR')]
    world_rows = []
    for isin, fund in world.iterrows():
        scored = ranks[ranks.ticker.eq(isin) & ranks.eligible & ranks['rank'].notna()]
        assert scored.date.is_unique
        chosen = regional.a.eq(isin) | regional.b.eq(isin)
        world_rows.append(dict(isin=isin, ticker=fund.symbol, indice=fund.motivo,
                               rotazioni_con_punteggio=len(scored),
                               miglior_rango_archiviato=scored['rank'].min(),
                               volte_in_coppia=chosen.sum()))
    save(pd.DataFrame(world_rows), 'world_opportunity_tr.csv')

    totals=[]; mapping=[]
    cross={'USA':{'TUR':'LU1900067601','SOXX':'IE00BMC38736','SMH':'IE00BMC38736',
                  'GDX':'IE00BQQP9F84','GDXJ':'IE00BQQP9G91'},'EU':{},'TR':{}}
    for market in ('USA','EU','TR'):
        catalog=policy.catalogs[market]
        active=policy.universo(market)
        excluded=catalog[~catalog.ammesso]
        observed=orders.query('market==@market')
        bad=observed[~observed.acquisto_conforme]
        local=plans[plans.market.eq(market)]
        assert len(local)==83 and (local.known<local.date).all()
        pair=local.dropna(subset=['a','b'])
        assert pair.cluster_a.ne(pair.cluster_b).all() and (pair[['cluster_a','cluster_b']]>=0).all().all()
        assert local.a.isna().equals(local.b.isna())
        policy.verifica_ordini(market,set(pair.a)|set(pair.b)|set(local.benchmark_riserva))
        policy.verifica_ordini(market,bad.sostituto.dropna())
        for t,row in excluded.iterrows():
            options=HOMOLOGUES[market].get(t,[])
            for alternative in options:
                assert alternative in active.index and active.at[alternative,'macro']==row.macro
            other=cross[market].get(t,'')
            if market=='EU' and row['isin'] in tr.index:other=row['isin']
            if other:policy.verifica_ordini('TR',[other])
            mapping.append(dict(market=market,originale=t,macro=row.macro,causa=row.motivo,
                                alternative_catalogo='|'.join(options),esposizione_disponibile_su_TR=other,
                                nota_TR=('stessa classe' if market=='EU' else 'esposizione affine, classe distinta') if other else '',
                                acquisti_storici=int(bad.originale.eq(t).sum())))
        totals.append(dict(market=market,originari=catalog.origine.ne('AGGIUNTO').sum(),
                           esclusi=len(excluded),aggiunti=active.origine.eq('AGGIUNTO').sum(),attivi=len(active),
                           banche=active.gruppo.eq('BANCHE').sum(),assicurazioni=active.gruppo.eq('ASSICURAZIONI').sum(),
                           world_opportunity=active.world_opportunity.sum(),rotazioni=len(local),
                           rotazioni_con_coppia=len(pair),acquisti_U90=len(observed),acquisti_non_conformi=len(bad)))
    save(pd.DataFrame(mapping),'esclusioni_e_sostituzioni.csv')
    save(pd.DataFrame(totals),'sintesi.csv')


if __name__=='__main__':
    main()
