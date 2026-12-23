"""EQ19. Trasferibilità diagnostica sui cataloghi regionali USA e UE del motore EQ14."""
from conto import *
def patch(q,area):
    raw=np.load(f'tmp17/{area}.npz')
    np.testing.assert_array_equal(q['tickers'][:-2],raw['names'])
    days=pd.DatetimeIndex(raw['dates'])
    idx=days.get_indexer(q['dates'])
    np.testing.assert_array_equal(np.diff(idx),1)
    assert idx[0]>=1
    o,c,l=[pd.DataFrame(raw[k][:idx[-1]+1]) for k in ['open','close','low']]
    pc=c.ffill().shift()
    for col,src in [('O',o.fillna(pc).fillna(1)),('C',c.ffill().fillna(1)),('L',l.fillna(pc).fillna(1)),('PC',pc.fillna(1)),('observed',o.notna()),('low_observed',l.notna()),('gap',(o/pc-1).fillna(0))]:
        q[col][:,:-2]=src.to_numpy()[idx]
    return q

def account(version,source):
    code=Path('eq13t/conti.py').read_text().split(" for label in ['A'")[0]
    code=code.replace("['USA','EU','TR']","['USA','EU']").replace("'tmp12/motore.so'","'tmp19/conto_estero.so'")
    code=code.replace(' days=pd.DatetimeIndex(q',""" if version=='EQ17':q=patch(q,m)
 days=pd.DatetimeIndex(q""")
    code=code.replace("none=np.ones_like(fixed)","none=np.ones_like(q['O'],dtype=np.float32)")
    code=code.replace("np.savez_compressed(T/('_'.join(base.values())+'.npz'),nav=nav,ordini=f,avvisi=ac)","save(m,label,s,days,mo,nav,f,q)")
    code+="""
 V=dict(np.load(T/f'{m}_CM.npz'))
 ix=V['ix'];schedule=np.isin(np.arange(n),ix).astype('u1')
 assert len(ix)==82 and np.all((ix>=mo[:-1])&(ix<mo[1:]))
 effect=np.searchsorted(ix,np.arange(n),side='right')-1
 pairs=source[m]
 for label,a in pairs.items():
  if version=='EQ14' and label!='U109': continue
  assert a.shape==(1,82,2) and a.dtype.kind in 'iu' and a.min()>=0 and a.max()<=cash
  assert np.all((a[:,:,0]!=a[:,:,1])|(a[:,:,0]==cash))
  ids=np.full((2,n,2),cash,dtype='i8')
  ids[1,ix[0]:]=a[0,effect[ix[0]:]]
  np.testing.assert_array_equal(ids[1,ix],a[0])
  V['ids']=ids
  for s in range(4):sim(m,label,4,s)
"""
    orders=[];monthly=[]
    def save(m,label,s,days,mo,nav,f,q):
        if version=='EQ14':
            file=Path('tmp12/ord14')/f'{m}_U109_90_{s}.npz'
            if file.is_file():
                gold=np.load(file)
                np.testing.assert_allclose(nav,gold['nav'],rtol=0,atol=1e-7)
                np.testing.assert_array_equal(f,gold['ordini'])
        else:
            orders.append(pd.DataFrame(dict(area=m,strategia=label,scenario=SC[s],data=days[f['day']],ticker=q['tickers'][f['id']],quantita=f['quantity'],prezzo=f['price'],costo=f['fee'])))
            monthly.append(pd.DataFrame(dict(area=m,strategia=label,scenario=SC[s],data=days[mo],capitale=nav[mo])))
    env=dict(version=version,patch=patch,save=save,source=source)
    exec(code,env)
    d=pd.DataFrame(env['results']).rename(columns={'ramo':'strategia'}).drop(columns=['modello']).assign(versione=version)
    if version=='EQ14':
        old=pd.read_csv('eq14/Fbase.csv').query("fase=='U109' and area!='TR'").set_index(['area','scenario']).sort_index()
        current=d.query("periodo=='intero'").set_index(['area','scenario']).sort_index()
        assert old.index.equals(current.index)
        for k in ['cagr','dd','ordini','finale','costi']:
            np.testing.assert_allclose(current[k],old[k],atol=1e-8,rtol=1e-10)
    else:
        export(pd.concat(orders),D/'conto_estero_ordini.csv.gz')
        export(pd.concat(monthly),R/'conto_estero_mesi.csv.gz')
    return d

if __name__=='__main__':
    source={m:dict(np.load(D/f'pairs_{m}.npz')) for m in ['USA','EU']}
    ref={m:{'U109':np.load(f'tmp12/storico{m}.npz')['U109'][None]} for m in source}
    for m in source:
        if 'U109' in source[m]:np.testing.assert_array_equal(source[m]['U109'],ref[m]['U109'])
    d=pd.concat([account('EQ14',ref),account('EQ17',source)])
    export(d,R/'conto_estero.csv.gz')
    print(d.query("periodo=='intero' and scenario=='base'")[['area','versione','strategia','cagr','dd','ordini','errore']].to_string(index=False))
