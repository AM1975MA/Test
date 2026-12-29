"""Riepilogo dei nove controlli per area e gruppo di prove. Solo lettura."""
from pathlib import Path
import pandas as pd
import sys
base=Path(sys.argv[1])
blocks={'test':'F06','extra':'F06B','rischio':'F06C'}
def amount(n):return f'{n:,.0f}'.replace(',','.')
print('| Fase | Conti | Saldi | Movimenti | Allarmi | Uscite urgenti in sospeso alla fine |')
print('|---|---:|---:|---:|---:|---:|')
tables=[]
for code,title in blocks.items():
    pairs=[(m,f'verifica_{m}_{code}.csv') for m in ['TR','USA','EU']]
    x=pd.concat([pd.read_csv(base/p) for m,p in pairs],ignore_index=True)
    tables.append(x)
    print('|',title,'·',' · '.join(f'[{m}]({p})' for m,p in pairs),'|',' | '.join(amount(x[c].sum()) for c in ('conti','saldi','movimenti','allarmi','urgenti_in_sospeso')),'|')
df=pd.concat(tables,ignore_index=True)
print('| Totale |',' | '.join(amount(df[c].sum()) for c in ('conti','saldi','movimenti','allarmi','urgenti_in_sospeso')),'|')
assert not df[df.metodo!='C'].premature.any()
assert not df[df.metodo.str.contains('E')].gap_nuovi.any()
assert not df[df.metodo=='EX'].oltre_due.any()
assert df.ordini_con_dati_incompleti.sum()==df.prezzi_precedenti_diversi.sum()==0
print(file=sys.stderr)
print(df.drop(columns=['massimo_posizioni','margine_min','errore_nav']).sum(numeric_only=True).to_string(),file=sys.stderr)
print('Errore massimo',df.errore_nav.max(),'margine minimo',df.margine_min.min(),file=sys.stderr)
print(df.groupby('area')['senza_apertura'].sum().to_string(),file=sys.stderr)
print(df.groupby('area')['margine_min'].min().to_string(),file=sys.stderr)
print('F06',tables[0].query('metodo=="C"').groupby('area').premature.sum().to_string(),file=sys.stderr)
