from pathlib import Path
import numpy as np,pandas as pd, hashlib
P=Path('tmp16');R=Path('eq16')
s=(P/'m4.py').read_text()
exec(s[s.index('START='):s.index('def stats(')])
data=[]
for m in ['EU','TR']:
 f=Path('inputs/Perseo_F29/frozen/corrette')/(m+'.npz')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==BAR_HASH[m]
 a=np.load(f);dates=pd.DatetimeIndex(a['dates']);names=pd.Index(a['names']);op=a['open'];cl=a['close'];bm=names.get_loc(BM[m])
 exec(__import__('textwrap').dedent(s[s.index('    logc='):s.index('    isw=')]))
 for j in np.flatnonzero((dates>='2024-12-02')&(dates<='2024-12-04')):
  k=j-1;dt=dates[j]
  exec(__import__('textwrap').dedent(s[s.index('        n,mx,mb,xx,bb,xb=moments'):s.index('        ids=np.flatnonzero')]).replace('mom=np.column_stack','before=eligible.copy();mom=np.column_stack').replace('eligible &= np.isfinite(mom).all(1)','eligible &= np.isfinite(mom[:,:-1]).all(1)'))
  data.append([m,dt,dates[k-252],np.isfinite(logc[k-252]).sum(),before.sum(),eligible.sum(),(eligible&np.isfinite(mom[:,-1])).sum()])
x=pd.DataFrame(data,columns='area piano t252 chiusure252 pre_mom senza_estremo252 ammissibili'.split());print(x.to_string(index=False));x.to_csv(R/'origine.csv',index=False)
