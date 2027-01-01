import pandas as pd
from pathlib import Path
out=Path(__file__).resolve().parent/'out'
a=pd.read_csv(out/'mediane.csv');m=pd.read_csv(out/'mesi_fasi.csv')
a.query("gruppo=='X7' and periodo=='2022-24' and scenario=='c1' and metodo in ['R','R2','Z','I150','F','M','U']").to_csv(out/'triennio.csv',index=False,float_format='%.10g')
a.query('gruppo=="X7" and periodo=="2022-24" and metodo in ["R","R2","Z","I150"]').to_csv(out/'stress.csv',index=False,float_format='%.10g')
m.query('gruppo=="X7" and (forte==1 or storico==1) and metodo in ["R","R2","F","Z","I150"]').to_csv(out/'picchi.csv',index=False,float_format='%.10g')
