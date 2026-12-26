from pathlib import Path
import numpy as np,pandas as pd
B=Path('W07')
s=Path(B/'donatori.py').read_text()
s=s[:s.index(' cal.to_csv')].replace(" t=env['get']()","").replace("  _,p=d.plans();cal['MOMENTO']=p.MOMENTO","  continue")
s+="""
 out=cal.join(ref[['MOMENTO']],rsuffix='_ref').loc[:'2026-10-31']
 out['ok']=out.MOMENTO.fillna(-1)==out.MOMENTO_ref.fillna(-1)
 out.to_csv(B/(m+'_verifica_mom.csv'))
 print(m,out.ok.value_counts())
"""
exec(s)
