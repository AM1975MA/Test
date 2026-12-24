"""Exploratory post-hoc after inspecting three dates, not part of prospective selection."""
from utility import *
rows=[];details=[];audit=[];effects=[];checks=[]
for m in areas:
 z=pd.read_pickle('private/'+m+'S.pkl');r=get('priv2/'+m+'.npz');q=get('privP/'+m+'_data.npz')
 p=z.prev.values;S=z.S.values;y=z.Y.values
 for scope in ['A2','catalog']:
  use=z.A.values if scope=='A2' else np.ones(len(z),bool)
  eligible=z.fire.values&use&use[p];g=z[eligible&z.false.notna()].copy()
  for (dt,s),j in g.groupby(['date','S']):
   details.append(dict(area=m,scope=scope,date=dt,direction=s,n=len(j),bad=j.false.sum(),families=j.fam.nunique(),prior=j.prior.median(),breadth5=j.breadth5.median(),breadth20=j.breadth20.median(),margin=j.margin.median(),market=j.market.median(),actual=j.Y.median()))
  for side in ['down','up']:
   side_ok=(S<0 if side=='down' else S>0)
   for label,margin in [('cross',0),('5pp',.05),('10pp',.1)]:
    group=(z.market5>margin)&(z.market20< -margin)&side_ok&eligible
    for sample,take in [('all',z.date>='2024'),('other',~z.date.isin(['2026-05-05','2025-08-04','2025-09-03'])),('2024',z.date<'2025'),('2025',z.date.str.startswith('2025')),('2026',z.date.str.startswith('2026'))]:
     for state in [True,False]:
      f=z[eligible&side_ok&take&(group==state)]
      rows.append(dict(area=m,scope=scope,side=side,rule=label,sample=sample,on=state,**counts(f)))
    # Mechanism test on the full catalogue, or only when A2 is known for both dates.
    action=group.values;C=np.where(action,-S,S)
    valid=use&(abs(y)>=.03);pair=valid&valid[p]&(p>=0);stable=pair&(y*y[p]>0);rev=pair&~stable
    right=S*y>0;after=C*y>0;ex=rev&right&right[p];new=rev&after&after[p];chg=C!=C[p]
    effects.append(dict(area=m,scope=scope,side=side,rule=label,actions=sum(action),false=sum(stable&chg),harm=sum(stable&chg&~after),exact=sum(new),lost=sum(ex&~new),gained=sum(~ex&new)))
 # Recount false alarms directly with independent month/id joins.
 merged=z.merge(z[['id','date','Y','S','A','t']].assign(idx=lambda d:d.date.str[:7].map(lambda x:str(pd.Period(x,freq='M')+1))),left_on=['id',z.date.str[:7]],right_on=['id','idx'],suffixes=('','_before'),validate='one_to_one')
 j=merged[merged.A&merged.A_before&(abs(merged.Y)>=.03)&(abs(merged.Y_before)>=.03)&(merged.S!=merged.S_before)]
 harm=j[(j.Y*j.Y_before>0)&(j.S*j.Y<0)];exact=j[(j.Y*j.Y_before<0)&(j.S*j.Y>0)]
 row=pd.read_csv('p15/sign.csv').query("scope=='A2' and period=='all' and rule=='base' and area==@m").iloc[0]
 assert len(harm)==row.damage and len(exact)==row.exact
 assert (harm.t-harm.t_before>=20).sum()==(z.fire&z.pairA&(z.false==1)).sum()
 for L in ['S','H20','H5']:
  raw=pd.read_pickle('private/'+m+L+'.pkl');v=raw[raw.fire&(raw.date>='2025')]
  assert ((v.pred>=.8)&(v.active==1)).equals(v.veto)
  for date,b in v.groupby(v.date.str[:7]):
   cut=raw[raw.date.str[:7]==date].t.min()
   past=raw[(raw.end<cut)&raw.false.notna()]
   rdate=past.groupby('date').false.mean()
   np.testing.assert_allclose(b.ref,(1+rdate.sum())/(2+len(rdate)),atol=1.e-10)
  checks.append(dict(area=m,study=L,n=len(v),dates=v.date.nunique(),fallback=sum(v.active==0),status='OK'))
for k,data in [('pullback',rows),('monthly_direction',details),('impact',effects),('audit',checks)]:write(data,'p15/'+k)
