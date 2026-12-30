from checks import *
def run():
 green()
 x=pd.read_parquet(P/'daily.parquet')
 x=x[(x.period=='history')&x.valid&x.A_net.notna()&x.B_net.notna()].copy()
 x['delta']=x.A_net-x.B_net
 y=pd.read_parquet(P/'pairs.parquet')
 y=y[(y.period=='history')&y.used&y.net.notna()&y.A.notna()].copy()
 y['C']=trade(1.,1.,y.flex0,y.flex,1.,1.)
 names=['A','G','B','C','net','gross_delta']
 g=y.groupby(D)
 ranks=g[names].rank()
 uid=g.ngroup()
 cen=ranks-ranks.groupby(uid).transform('mean')
 unit=cen/np.sqrt(cen.pow(2).groupby(uid).transform('sum')).replace(0,np.nan)
 u=g[D].first().reset_index(drop=True)
 v=u.copy()
 for k in names[:4]:
  for n in names[-2:]:
   v[k+'_'+n]=(unit[k]*unit[n]).groupby(uid).sum(min_count=1)
 shared=v.dropna()
 d=shared.groupby(KEY).mean().drop(columns='sid')
 d['eligible']=g.size().ge(2).groupby(level=[0,1,2]).sum()
 d['common']=shared.groupby(KEY).size()
 d.to_csv(R/'ic_common.csv')
 rows=[];legs=[]
 for key,b in x.groupby(KEY):
  a=b.sort_values('delta',ascending=False);s=a.delta
  cross=a.A_cluster_id!=a.B_cluster_id
  dates=a.date.dt.year==2026
  rows.append(dict(**dict(zip(KEY,key)),n=len(s),total=s.sum(),peak_date=a.date.iloc[0],peak=s.iloc[0],worst=s.iloc[-1],no_peak=s.iloc[1:].mean(),no_worst=s.iloc[:-1].mean(),trim_one=s.iloc[1:-1].mean(),trim_three=s.iloc[3:-3].mean(),median=s.median(),n_cross=cross.sum(),cross_total=s[cross].sum(),same_total=s[~cross].sum(),n_2026=dates.sum(),sum_2026=s[dates].sum(),changed_2026=((a.A_asset!=a.B_asset)&dates).sum(),wins_2026=((s>1.e-9)&dates).sum(),loss_2026=((s< -1.e-9)&dates).sum()))
  legs.append(pd.concat([a.iloc[:3],a.iloc[-3:]])[D+['date','A_asset','B_asset','A_flag','B_flag','asset0','delta','A_cluster_id','B_cluster_id']])
 pd.concat(legs).to_parquet(P/'influence.parquet',index=False)
 r=pd.DataFrame(rows);r.to_csv(R/'influence.csv',index=False)
 print(r[r.view=='RESEARCH'][['market','H','peak_date','peak','no_peak','trim_one','trim_three','n_cross','cross_total','same_total','changed_2026','wins_2026','loss_2026']].round(2).to_string(index=False))
 print(d.loc['USA'].round(4).to_string())
if __name__=='__main__':run()
