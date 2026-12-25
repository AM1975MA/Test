from ranking import *
import sys
def verify(m):
 z=np.load('inputs/Perseo_F29/frozen/corrette/'+m+'.npz');dates=pd.DatetimeIndex(z['dates']);x=np.log(z['close'])
 assert dates.is_unique and dates.is_monotonic_increasing
 ix=np.flatnonzero(~dates.to_period('M').duplicated())+1
 hs=ix[(dates[ix]>='2020-01-02')&(dates[ix]<'2026-11-02')]
 assert len(hs)==82
 ref=pd.read_csv(R/f'selezioni_{m}.csv')
 cand=pd.read_csv(R/f'candidati_{m}.csv')
 fx=pd.read_csv(R/f'fit_{m}.csv').set_index('piano')
 eco=pd.read_csv(R/f'economici_{m}.csv',float_precision='round_trip').pivot(index='al',columns='id',values='log')[labels]
 crit=pd.read_csv(R/f'criteri_{m}.csv',float_precision='round_trip')
 rng=np.random.default_rng(20261225)
 rows=[]
 for t in range(27,len(hs)):
  h=hs[t];date=str(dates[h].date())
  mature=eco.loc[:str(dates[h-5].date())]
  assert len(mature)>=12
  score=mature.to_numpy().mean(0)
  cm=crit[crit.data==date].set_index('id').loc[labels]
  np.testing.assert_allclose(score,cm.log_netto_medio,atol=1.e-12,rtol=0)
  # Risultati successivi alla soglia resi inutilizzabili prima di ricomporre la decisione.
  alt=eco.copy();alt.iloc[len(mature):]=rng.normal(100,50,alt.iloc[len(mature):].shape)
  np.testing.assert_array_equal(alt.loc[:str(dates[h-5].date())].values,mature.values)
  # Rifare la sequenza dal primo prezzo con informazioni disponibili solo alla vigilia.
  for test in (['taglio','futuro_alterato'] if (t-27)%6==0 else ['taglio']):
   if test=='taglio':y=x[:h].copy()
   else:
    y=x.copy();y[h:]=rng.normal(5,2,y[h:].shape)
   p,a,f,gaps,skip=rolling(y,hs[:t+1])
   assert f[h][2]==fx.loc[date,'hash']
   assert np.array_equal(p[h],cand[cand.data==date][['a','b']].values)
   k,top,n=choose(a,h)
   np.testing.assert_allclose(top,cm.percentile_media,atol=1.e-12,rtol=0)
   k['E']=int(score.argmax())
   for v,i in k.items():
    rec=ref[(ref.data==date)&(ref.metodo==v)].iloc[0]
    assert rec.id==labels[i] and np.array_equal(p[h][i],[rec.a,rec.b]) and rec.validazioni==n and rec.verifica_netto==len(mature)
   rows.append([m,date,test,dates[h-1].date(),len(mature),n,len(k),0])
 pd.DataFrame(rows,columns='area piano prova prezzi_fino intervalli_netto gruppi_rank scelte scarti'.split()).to_csv(R/f'audit_{m}.csv',index=False)
 print(m,len(rows),flush=True)
for m in sys.argv[1:]:verify(m)
