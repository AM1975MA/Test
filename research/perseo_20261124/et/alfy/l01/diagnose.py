from checks import *
def run():
 green()
 z=pd.read_parquet(P/'pairs.parquet')
 a=z[z.period.eq('history')&z.A.notna()].copy()
 a['C']=trade(1.,1.,a.flex0,a.flex,1.,1.)
 a['uid']=a.groupby(D).ngroup()
 g=a.groupby('uid')
 data=g[D+['date','used']].first()
 valid=data.used&g.net.count().ge(2)
 names=['B','G','A','C']
 sel={n:a.loc[g[n].idxmax()].set_index('uid') for n in names}
 u=a[a.net.notna()&a.used].copy()
 rg=u.groupby('uid')
 ranks=rg[names+['net','gross_delta']].rank()
 centered=ranks-ranks.groupby(u.uid).transform('mean')
 unit=centered/np.sqrt(centered.pow(2).groupby(u.uid).transform('sum')).replace(0,np.nan)
 metrics=[]
 for r,y in [('net','net'),('gross','gross_delta')]:
  for n in names:
   k=r+'_'+n
   data[k]=(unit[n]*unit[y]).groupby(u.uid).sum(min_count=1).fillna(0)
   metrics.append(k)
  for n,m in [('A','B'),('B','C')]:
   k=r+'_'+n+'-'+m
   data[k]=data[r+'_'+n]-data[r+'_'+m];metrics.append(k)
 for n in ['A','B']:
  data[n+'_vs_cost']=sel[n].net-sel['C'].net
  metrics.append(n+'_vs_cost')
 data['A_known']=sel['A'].C;data['B_known']=sel['B'].C
 data['A_paid']=-sel['A'].cost_delta;data['B_paid']=-sel['B'].cost_delta
 z0=data[valid].copy()
 z0.to_parquet(P/'diagnostic.parquet',index=False)
 rows=[];names_out=[]
 for key,y in z0.groupby(KEY):
  f=dict(zip(KEY,key));v=y.index
  for k in metrics:rows.append(dict(**f,measure=k,**stats(y[k])))
  s=sel['A'].loc[v];b=sel['B'].loc[v]
  ok=s.net.notna()&b.net.notna()
  gap=(s.net-b.net).where(ok)
  # Exclude an identity symmetrically wherever it is selected by either method.
  legs=pd.concat([pd.DataFrame(dict(asset=s.asset,delta=gap)),pd.DataFrame(dict(asset=b.asset,delta=gap))]).reset_index().drop_duplicates(['uid','asset'])
  sums=legs.groupby('asset').delta.agg(['count','sum'])
  sums['omit']=(gap.sum()-sums['sum'])/(gap.count()-sums['count'])
  sums.reset_index().assign(**f).to_parquet(P/('omit_%s_%s_%d.parquet'%key),index=False)
  names_out.append(dict(**f,n=ok.sum(),changed=(ok&s.asset.ne(b.asset)).sum(),wins=(gap>1e-8).sum(),losses=(gap< -1e-8).sum(),min_omit=sums.omit.min(),max_omit=sums.omit.max(),posA=s.asset.nunique(),posB=b.asset.nunique(),knownA=-y.loc[ok,'A_known'].mean(),paidA=-y.loc[ok,'A_paid'].mean(),knownB=-y.loc[ok,'B_known'].mean(),paidB=-y.loc[ok,'B_paid'].mean()))
 df=pd.DataFrame(rows);df['holm']=holm(df.p)
 df.to_csv(R/'diagnostic.csv',index=False)
 vals=df.pivot(index=KEY,columns='measure',values='mean').reset_index().merge(pd.DataFrame(names_out),on=KEY,validate='1:1')
 vals.to_csv(R/'attribution.csv',index=False)
 print(vals[KEY+['net_A','gross_A','net_B','gross_B','net_C','gross_C','A_vs_cost','min_omit','knownA']].round(4).to_string(index=False))
if __name__=='__main__':run()
