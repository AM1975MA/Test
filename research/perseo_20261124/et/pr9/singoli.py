"""Omissioni prima dei movimenti, incluso il controllo rigenerato a 14 cifre."""
import monte as m
import sys,inspect
from temi import eventi,ids
name=sys.argv[1]
assert name in [t[0] for t in eventi]+['intero']
src=inspect.getsource(m.main)
src=src.replace('set(u.ticker.iloc[info(u)])','set(u.ticker.iloc[ids(u,t[2])] for t in eventi if t[0]==name)').replace('blocked.sum()==3','blocked.sum()==len(nomi)')
for val in ['ridotto.csv','ordini_ridotto.csv','monte','monte_temi']:
    src=src.replace("'"+val+"'","'"+val.replace('.csv','')+'_'+name+('.csv' if '.' in val else '')+"'")
v=dict(vars(m),name=name,ids=ids)
src=src.replace('primo_scarto=min(',"primo_scarto='' if name=='intero' else min(")
exec(src,v);v['main']()
