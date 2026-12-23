from pathlib import Path
import numpy as np,pandas as pd
T18=Path('tmp18');T18.mkdir(exist_ok=True)
x=pd.read_csv('tmp17/conflitti.csv').query("tipo=='da verificare' and area=='TR'")
s=Path('eq17/conti.py').read_text().split('for version,barfile,rules in')[0]
exec(s)
run_source=run_source.replace("R=Path('eq17');T16=Path('tmp17')","R=Path('eq18');T16=Path('tmp18')").replace("else T16)/k/","else Path('tmp17'))/k/").replace('for s in [0,3]:','for s in [0]:').replace('for start in [0,48]:','for start in [0]:').replace('     row.update(catena=', '''     if version in ['base18','soloUBUD']:
      tracce.append(pd.DataFrame(dict(caso=version,paniere=row['paniere'],regola=rule,data=days[f['day']],codice=cat[f['id']],qta=f['quantity'],stop=f['stop'])))
     row.update(catena=''')
tracce=[];rules=['H','C','G'];out18=[]
def cambia(frame):
 frame=frame.copy()
 z=dict(np.load('tmp17/barre.npz'));q=np.load('tmp15/prezzi.npz');d=pd.DatetimeIndex(q['dates']);names=pd.Index(q['tickers'][:-2])
 frame=frame.loc[frame.data.isin(d.strftime('%Y-%m-%d'))]
 a=z['raw'];u=d.get_indexer(frame.data);v=names.get_indexer(frame.codice)
 assert (u>=0).all() and (v>=0).all()
 np.testing.assert_allclose(a[u,v,:5],frame['oOLC lOLC hOLC cOLC vOLC'.split()],atol=1.e-5)
 a[u,v,:5]=frame['oFT lFT hFT cFT vFT'.split()].values
 # Preistoria per la mediana e la chiusura precedente.
 days=pd.DatetimeIndex(np.load('tmp17/TR.npz')['dates']);off=days.get_loc(d[0])
 cols=np.unique(v);pre=np.load('tmp17/olc.npy',mmap_mode='r')[:off,cols,:].copy()[:,:,[0,2,1,3,4,5,6,7]]
 full=np.concatenate([pre,a[:,cols]],axis=0);o,l,h,c,w,div,sp,obs=np.moveaxis(full,2,0)
 ok=(obs==1)&(w>0)&(l>0)&(h>=l)&(c>0)&(o>0)&(o<=h+1e-6)&(o>=l-1e-6)
 pc=pd.DataFrame(np.where(ok,c,np.nan)).ffill().shift().to_numpy()[off:]
 md=pd.DataFrame(np.where(ok,w,0)).rolling(20).median().shift().fillna(0).to_numpy()[off:]
 # Aggiornare solo sulle finestre toccate.
 for ij,col in enumerate(cols):
  for i0 in u[v==col]:
   z['med'][i0+1:i0+21,col]=md[i0+1:i0+21,ij]
   i1=np.flatnonzero(ok[off+i0+1:,ij]);end=i0+2+i1[0] if len(i1) else len(d)
   z['pc'][i0+1:end,col]=pc[i0+1:end,ij]
 np.savez('tmp18/alt.npz',**z)
patch=pd.read_csv('tmp18/proposte_nominali.csv')
sx=x.merge(patch,left_on=['codice','data'],right_on=['isin','data'],validate='one_to_one')
assert len(sx)==len(patch)
for a1,a2 in zip('ohlcv',['open','high','low','close','volume']):sx[a1+'FT']=sx[a2]
for version in ['base18','21ago','altre','tutte','soloUBUD','nominali']:
 barfile='tmp17/barre.npz'
 if version!='base18':
  mask=x.data=='2020-08-21'
  cambia(sx if version=='nominali' else x[x.symbol=='UBUD.DE'] if version=='soloUBUD' else x[mask] if version=='21ago' else x[~mask] if version=='altre' else x);barfile='tmp18/alt.npz'
 exec(run_source)
 df=pd.DataFrame(rows);out18.append(df)
 if version in ['base18','soloUBUD']:
  f=pd.concat(tracce);f[f.caso==version].to_csv(T18/('ordini.csv.gz' if version=='base18' else 'ordini_ubud.csv.gz'),index=False)
 if version=='base18':
  ref=pd.read_csv('tmp17/conti_rettificata.csv').query("scenario=='base' and partenza==0 and regola in ['C','H','G']")
  for a in ['cagr','finale','dd','ordini']:
   np.testing.assert_allclose(*[b.set_index(['regola','paniere'])[a].sort_index().values for b in [df,ref]],atol=1e-9,rtol=1e-12)
 pd.concat(out18).to_csv(T18/'conti.csv',index=False)
