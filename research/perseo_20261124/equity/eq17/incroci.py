from inventario import *
x=np.load(T/'olc.npy',mmap_mode='r')
p=np.load(T/'TR.npz');c=cat.loc[p['names']];d=pd.DatetimeIndex(p['dates'])
a=pd.read_csv(T/'disaccordi.csv');a=a[a.area=='TR'].copy()
i=d.get_indexer(a.data)
ids=[]
for k,r in zip(i,a.itertuples()):
 test=x[k,:,:5];match=np.where((abs(test[:,0]-r.oFT)<=.0052)&(abs(test[:,3]-r.cFT)<=.0052)&(test[:,4]==r.vFT))[0]
 ids.append(c.symbol.iloc[match[0]] if len(match)==1 else None)
a['alt']=ids
print(a.groupby(['symbol','alt']).data.agg(['min','max','count']).sort_values('count',ascending=False).head(18))
print(a.groupby('symbol').data.agg(['min','max','count']).sort_values('count',ascending=False).head(18))
a.to_csv(T/'incroci.csv',index=False)
for s in ['UINF.DE','EUIN.DE','6AQQ.DE']:
 k=c.index.get_loc(c[c.symbol==s].index[0]);f=pd.read_csv(T/'ft'/(s[:-3]+'_full.csv.gz'),index_col=0,parse_dates=True).reindex(d)
 v=pd.DataFrame({'olc':x[:,k,3],'FT':f.c,'v':x[:,k,4],'vFT':f.v,'q':p['close'][:,k]})
 print(s,v.loc['2024-11-11':'2024-11-15'].to_string(),v.tail(14).head(9))
