"""Verifica dell'istantanea italiana di dicembre, dell'origine U19 e del filtro di minore ampiezza in U91."""
from pathlib import Path
import pandas as pd,numpy as np,sys
a,b,inputs,out=[Path(x).resolve() for x in sys.argv[1:]]
F=a/'inputs/Perseo_F29/frozen/project'
cat=pd.read_csv(a/'W17/privato/universo.csv').query("market=='TR'").set_index('isin')
old=pd.read_csv(next(inputs.rglob('tr1846_origine.csv.gz'))).set_index('isin')
published=pd.read_csv(next(inputs.rglob('tr_italia_isin.csv'))).set_index('isin')
base=pd.read_csv(F/'u64/results/CATALOGO_TR.csv').set_index('isin')
assert all(d.index.is_unique for d in (cat,old,published,base))
assert set(base.index)==set(published.index) and (old.in_tr&old.tradable).all()
extra=base.index[base.symbol.isin(['XAD5.DE','EXXY.DE','OD7F.DE','OD7L.DE'])]
included=old.index.intersection(published.index)
excluded=old.index.difference(published.index)
assert len(extra)==4 and (base.loc[extra,'status']=='AMMISSIBILE').all()
assert set(cat.index)==set(included)|set(extra)
assert set(cat.index[cat.origine.eq('AGGIUNTO')])==set(extra)
assert cat.pagina_tr.eq(published.loc[cat.index,'pagina_pdf']).all()
rank=pd.concat([pd.read_csv(x) for x in sorted((F/'u76/results/TR').glob('CANDIDATI_*.csv.gz'))])
rank=rank[rank.date<'2026-11-02'].copy()
assert set(rank.ticker)==set(old.index)
orders=pd.read_csv(a/'W09/TR_MOMENTUM_2020.csv')
orders=orders[(orders.date<'2026-11-02')&orders.signed_notional.gt(0)]
rows=[]
for label,ids in [('origine_ammessa',included),('origine_esclusa',excluded),('aggiunte',extra),('altre_del_registro',published.index.difference(cat.index))]:
    scores=rank[rank.ticker.isin(ids)]
    buys=orders[orders.ticker.isin(ids)]
    ranked=scores[scores['rank'].notna()]
    rows.append(dict(blocco=label,isin=len(ids),in_origine=ids.isin(old.index).sum(),registro_italiano=ids.isin(published.index).sum(),censimento_U64=ids.isin(base.index).sum(),ammesse_U64=(base.reindex(ids).status=='AMMISSIBILE').sum(),paniere_U91=ids.isin(cat.index).sum(),con_prezzo_U109=cat.reindex(ids).prima.count(),righe_U76=len(scores),ranghi_U76=len(ranked),primo_rango=ranked.date.min(),ultimo_rango=ranked.date.max(),rango_migliore=ranked['rank'].min(),prime_dieci=ranked['rank'].le(10).sum(),acquisti_donatore=len(buys)))
v=pd.DataFrame(rows)
print(v.to_string(index=False),flush=True)
v.to_csv(out/'listino.csv',index=False)
