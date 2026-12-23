from inventario import *
import textwrap
s=Path('tmp16/m4.py').read_text()
exec(s[s.index('START='):s.index('def stats(')])
data=[]
for m in ['EU','TR','USA']:
 for tag in ['F29','Q','EQ17']:
  a=carica(m,base=tag=='F29') if tag!='EQ17' else np.load(T/(m+'.npz'))
  dates=pd.DatetimeIndex(a['dates']);names=pd.Index(a['names']);op=a['open'];cl=a['close'];bm=names.get_loc(BM[m])
  exec(textwrap.dedent(s[s.index('    logc='):s.index('    isw=')]))
  for j in np.flatnonzero((dates>='2024-12-02')&(dates<='2024-12-04')):
   k=j-1;dt=dates[j]
   exec(textwrap.dedent(s[s.index('        n,mx,mb,xx,bb,xb=moments'):s.index('        ids=np.flatnonzero')]).replace('mom=np.column_stack','before=eligible.copy();mom=np.column_stack').replace('eligible &= np.isfinite(mom).all(1)','eligible &= np.isfinite(mom[:,:-1]).all(1)'))
   data.append([tag,m,dt,dates[k-252],np.isfinite(logc[k-252]).sum(),before.sum(),eligible.sum(),(eligible&np.isfinite(mom[:,-1])).sum()])
x=pd.DataFrame(data,columns='base area piano t252 chiusure252 pre_mom senza_estremo252 ammissibili'.split());print(x.to_string(index=False));x.to_csv(R/'origini.csv',index=False)
