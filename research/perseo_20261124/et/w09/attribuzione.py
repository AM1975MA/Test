"""Diagnosi a obiettivi e coefficienti invariati, successiva all'analisi di sensibilità."""
from pathlib import Path
src=Path('W09/account.py').read_text()
exec(src[:src.index('pred=model.train')])
sys.path.insert(0,str(Path('et12/code').resolve()))
import stima08,types
px=types.ModuleType('stop')
px.__dict__.update(np=np,pd=pd,model=stima08,BASE=.055)
txt=Path('et182/prices.py').read_text()
exec(txt[txt.index('def brake('):txt.index('    return score, alert')+len('    return score, alert')],px.__dict__)
m='TR';z=model.market(m);n=z.n
buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
plan=np.isin(np.arange(n),z.ix).astype('u1')
goals=np.load('../W08/obiettivi.npz')
params=pd.read_csv(R/'param.csv',parse_dates=['month'],float_precision='round_trip').set_index(['month','feature'])
saved=np.load(R/'grid_TRd2.npz')
prior=np.load(R/'grid_TRrisk.npz')
name='IE000XAGSCY5';i=z.days.get_loc('2024-01-02');j=pd.Index(z.q['tickers']).get_loc(name)
bars=pd.DatetimeIndex(['2023-12-04','2023-12-05','2023-12-06'])
cal=pd.DatetimeIndex(saved['calendar']);ix=cal.get_indexer(bars)
assert ix.min()>=0 and np.isnan(prior['close'][ix,j]).all()
def stop(g):
 q={k:saved[k] for k in ('dates','calendar','tickers','bm','close','O')}
 if g=='senza3':q['close'][ix,j]=np.nan
 if g=='futuro':q['close'][cal>=z.days[i],j]=np.nan
 score,alert=px.brake(q,params)
 return score[i,j],q['sig'][i,j],q['dist'][i,j]
a=stop('base');b=stop('senza3')
assert a==stop('futuro') and a[2]==saved['dist'][i,j] and b[2]==prior['dist'][i,j]
print(a,b,flush=True)
rows=[]
for case in ['base','singolo_stop','prima_Q']:
 q=readq('TR','risk' if case=='prima_Q' else 'd2')
 if case=='singolo_stop':q['dist'][i,j]=b[2]
 z.q=q;z.book=broker.Broker(q,q['bm'].item())
 for key in ['E0414','S11']:
    t=model.path(m,0,co.recipes[key].typ)
    ids,w=[goals[m+'_'+key+'_'+nm].copy() for nm in ['ids','weights']]
    _,nav,_,fills=co.compute(z,t,key,0,ids,w,0,np.zeros(n,np.int32),plan,buf,arr)
    co.check(z,key,0,0,fills,nav,None)
    if case!='singolo_stop':np.testing.assert_equal(nav,np.load(B/'nav.npz')['TR_'+key+'_'+case])
    assert ((fills['day']==i)&(fills['id']==j)&(fills['stop']==1)).sum()==1
    for start in [0,i,z.days.searchsorted('2024-02-01')]:
        v=nav[start:];years=(z.days[-1]-z.days[start]).days/365.2425
        c=100*((v[-1]/v[0])**(1/years)-1);dd=100*(1-v/np.maximum.accumulate(v)).max()
        rows.append([key,case,z.days[start],q['dist'][i,j],c,dd])
df=pd.DataFrame(rows,columns='modello caso inizio distanza_2_gen CAGR DD'.split())
df.to_csv(B/'attribuzione.csv',index=False)
print(df.pivot(index=['modello','inizio'],columns='caso',values='CAGR'))
