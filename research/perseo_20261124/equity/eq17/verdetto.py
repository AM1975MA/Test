from inventario import *
x=pd.read_csv(T/'conti_rettificata.csv');v=pd.read_csv(T/'conti_volume.csv');z=x[(x.scenario=='base')&(x.partenza==0)&(x.regola=='G')];y=v[(v.scenario=='base')&(v.partenza==0)&(v.regola=='G')]
print('G volume',sum(z.volume_zero>0),z.volume_zero.sum(),z.loc[z.paniere==0,['oltre_volume','non_convalidati','volume_zero']],sum(abs(z.set_index('paniere').cagr.sort_index()-y.set_index('paniere').cagr.sort_index())>1e-10))
assert z.volume_zero[z.paniere==0].item()==0
m=x[(x.scenario=='base')&(x.partenza==0)].pivot(index='paniere',columns='regola',values='cagr')
for a,b in [('G','H'),('G','Q'),('G','C'),('G','F'),('COMPRA','CASSA')]:
 d=(m[a]-m[b]).drop(0);print(a,b,(d>1.e-10).sum(),(d<-1.e-10).sum(),(abs(d)<=1.e-10).sum(),d.median())
k=pd.read_csv(T/'variazioni.csv').drop_duplicates(['isin','data'])
assert k.shape[0]==9001 and k.prima_close.isna().sum()==7012
print('issue',pd.read_csv(T/'conflitti.csv').query("tipo=='da verificare'").drop_duplicates(['symbol','data']).shape)
a=pd.read_csv(T/'D2_riscontri.csv');assert a.conferma.all()
cov=[]
for s,lo,hi in [('G2X','2025-09-03','2025-10-02'),('W1TB','2025-09-03','2025-10-02'),('VVSM','2026-07-02','2026-08-04'),('CIB0','2026-07-02','2026-08-04')]:
 f=pd.read_csv(T/'ft'/(s+'_full.csv.gz'),index_col=0).sort_index()
 y0=pd.read_csv(T/'yahoo'/(s+'.DE.csv.gz'),index_col=0).sort_index()
 y=y0.reindex(f.index)
 b=(y.volume>0)&(f.v>0)
 diff=(f.loc[b,['o','h','l','c']].values-y.loc[b,['open','high','low','close']].values)
 assert abs(diff).max()<.0052
 med=f.loc[f.index<lo].tail(20).v.median()
 cov.append([s,lo,hi,b.sum(),abs(diff).max(),(y.volume[b]!=f.v[b]).sum(),med,np.floor(med*.01),y.open[hi]/y.open[lo]-1])
p=pd.DataFrame(cov,columns='ticker dal al comuni errore_prezzo_max volumi_diversi mediana_FT limite_FT lordo'.split())
p.to_csv(T/'quattro.csv',index=False);print(p.to_string(index=False))
u=pd.read_csv(T/'universo.csv');af=pd.read_csv(T/'fonti.csv').rename(columns={'ticker':'symbol'});u=u.merge(af[['symbol','FT','Yahoo']],on='symbol')
f=pd.read_csv(T/'variazioni.csv');f['tipo']=np.select([f.prima_close.isna(),f.close.isna()],['integrate','escluse'],default='sostituite')
u=u.merge(f.groupby(['area','codice','tipo']).size().unstack().reset_index(),on=['area','codice'],how='left')
for col,fn in [('residui5','residui'),('conflitti','conflitti')]:
 a=pd.read_csv(T/(fn+'.csv'))
 if col=='conflitti':a=a.query("tipo=='da verificare'")
 u=u.merge(a.groupby(['area','codice']).size().rename(col).reset_index(),how='left')
for k in ['integrate','escluse','sostituite','residui5','conflitti']:u[k]=u[k].fillna(0).astype(int)
u.to_csv(T/'indice.csv',index=False)
