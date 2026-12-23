from inventario import *
import zipfile
a=carica('TR');d=pd.DatetimeIndex(a['dates']);cat=cat.loc[a['names']]
raw=np.full((*a['close'].shape,9),np.nan)
with zipfile.ZipFile(next(Path('archive').glob('OLC108*.zip'))) as arc:
 for j,s in enumerate(cat.symbol):
  fn='OLC108/data/prices/'+s+'.csv.gz'
  if fn not in arc.NameToInfo:continue
  b=pd.read_csv(arc.open(fn),compression='gzip',parse_dates=['date'],index_col='date')
  assert b.index.is_unique
  raw[:,j]=b.reindex(d)[['open','high','low','close','volume','dividend','split_ratio','observed','adj_close']].to_numpy(float)
np.save(T/'olc.npy',raw)
o,h,l,c,v,div,sp,obs,adj=np.moveaxis(raw,2,0)
p=a['close']>0;miss=np.maximum.accumulate(p,0)&np.maximum.accumulate(p[::-1],0)[::-1]&~p
print('raw trades',((v>0)&miss).sum(),'vol0',((v==0)&miss).sum(),'null',(np.isnan(v)&miss).sum(),'no close raw',np.isnan(c[miss]).sum())
print(pd.Series(((v>0)&miss).sum(0),index=cat.symbol).nlargest(10))
print('missing open where close valid',((~(a['open']>0))&p).sum(),'price mismatches',((np.abs(a['close']-adj)>.00001)&p).sum())
print('categories',cat.listing_first_date.isna().sum(),cat.symbol.nunique())
print(pd.Series(((v>0)&miss).sum(1),index=d).nlargest(10))
