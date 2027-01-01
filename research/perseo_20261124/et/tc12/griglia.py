from pathlib import Path
import pandas as pd
p=Path(__file__).parent/'out'
a=pd.read_csv(p/'conti.csv')
f=a[a.rientro.isin(['D05','F21','REL5'])].copy()
assert len(f)==108 and f.groupby(['area','scenario']).size().eq(9).all()
f=f.merge(a[a.ingresso=='Z'][['area','scenario','saldo','ord_pct','forti_pct','proprio_forti_pct','cinque_forti_pct']],on=['area','scenario'],suffixes=('','_Z'),validate='many_to_one')
cols='area scenario ingresso rientro cambi durata saldo saldo_Z vsZ vsI ord_pct ord_pct_Z forti_pct forti_pct_Z persi min_pp aggregato pieno cinque_forti_pct cinque_forti_pct_Z proprio_n_forti proprio_forti_pct proprio_forti_pct_Z'.split()
f[cols].to_csv(p/'griglia.csv',index=False,float_format='%.10g')
