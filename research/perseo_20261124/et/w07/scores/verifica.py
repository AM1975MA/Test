from modello import *
summ=[]
for m in ['EU','USA','TR']:
 pred=load(P/f'{m}.pkl')
 for year in range(2019,2027):
  refs=[]
  for expert in (['EU','USA'] if m=='TR' and year<2021 else [m]):
   folder=Path(f'results/fits/{expert}_{year}');path=folder/'PREDICTIONS.pkl'
   assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads((folder/'FINALIZED.json').read_text())['prediction_sha256']
   r=load(path)
   refs.append(r[r.market.eq(m)])
  ref=pd.concat(refs).groupby(KEYS,as_index=False).mean() if len(refs)>1 else refs[0]
  a=pred[pred.signal_date.dt.year.eq(year)].set_index(KEYS).sort_index()
  b=ref.set_index(KEYS).sort_index()
  assert a.index.equals(b.index)
  diff=(a-b).abs();mx=diff.max().max();bad=(diff>1e-12).sum().sum()
  assert a.isna().equals(b.isna())
  summ.append([m,year,len(a),mx,bad]);print(summ[-1],flush=True)
pd.DataFrame(summ,columns='area anno righe errore scarti'.split()).to_csv(P/'parita_predittori.csv',index=False)
