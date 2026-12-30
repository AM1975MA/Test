from core_i import *
from screen_i import EXTRA
def audit():
 ready()
 folds=pd.read_csv(G/'results/folds.csv')
 folds=folds[folds.adv.eq(1e6)].drop(columns='adv')
 refit=pd.read_csv(R/'refit_folds.csv')
 assert len(folds)==144
 pd.testing.assert_frame_equal(folds[folds.market=='USA'].reset_index(drop=True),refit)
 folds.to_csv(R/'folds.csv',index=False)
 out=[]
 for key in ['TR','EU','USA','screen']:
  m='USA' if key=='screen' else key
  base=Path('cache')/('screen' if key=='screen' else 'rebuild')
  a=pd.read_parquet(base/(m+'_members.parquet'))
  g=a.groupby(['view','sid','cluster'],observed=True)
  assert g.keep.sum().eq(1).all() and (a.loc[a.keep,'adv21']==g.adv21.transform('max')[a.keep]).all()
  assert not a.duplicated(['view','sid','asset']).any() and a.adv21.min()>=1e6
  if m=='USA':
   assert not a.asset.isin(['FFR','FRAK','BTF','WBND']).any()
   if key=='screen':assert not a.asset.isin(EXTRA).any()
  x=pd.read_parquet(base/(m+'_features.parquet'),columns=['asset','view','sid','pc1','pc2','pc3','approved_for_model'])
  assert not x.approved_for_model.any()
  assert len(x)==a.keep.sum() and len(x.merge(a[a.keep],on=['asset','sid','view'],validate='1:1'))==len(x)
  basis=x[['pc1','pc2','pc3']].to_numpy()
  d=pd.read_parquet(base/(m+'_outcomes.parquet'),columns=['asset','view','sid','H','early','entry','exit','maturity','approved_for_model','fwd','y_vol','y_resid'])
  assert (d.exit<=d.maturity).all() and (d.entry<=d.exit).all() and not d.approved_for_model.any()
  present=d[['fwd','y_vol','y_resid']].notna().all(axis=1)
  t=d.assign(present=present).groupby(['view','H','sid'],observed=True).present.agg(['sum','mean']).reset_index()
  sch=t[(t['sum']>=10)&(t['mean']>=.8)]
  split=pd.read_csv(R/'screen_folds.csv') if key=='screen' else folds[folds.market==m]
  for (v,h),u in split.groupby(['view','H']):
   fit=sch[(sch['view']==v)&(sch.H==h)].sid.to_numpy()
   period=[]
   for r in u.itertuples():
    dates=fit[(fit>=r.first_fit)&(fit<=r.last_fit)&((fit-r.first_fit)%h==0)]
    assert len(dates)==r.train_n and (np.diff(dates)>=h).all()
    assert dates[-1]+1+h==r.max_label and r.first_test-r.max_label>h
    assert (r.last_test-r.first_test)==h*(r.scheduled-1)
    period.extend(range(r.first_test,r.last_test+1,h))
   assert (np.diff(period)==h).all()
   y=d[(d['view']==v)&(d.H==h)]
   b=a[a['view']==v]
   out.append([key,v,h,len(u),len(period),u.train_n.min(),(u.first_test-u.max_label-1).min(),len(b),b.keep.sum(),len(y),y.fwd.isna().sum(),y.early.sum()])
  for k,ix in x.groupby(['sid','view'],observed=True).indices.items():
   B=basis[ix]
   np.testing.assert_allclose(B.T@B,np.eye(3),atol=1.e-6)
  print(key,'ok',flush=True)
 pd.DataFrame(out,columns=['panel','view','H','folds','scheduled','min_train','min_embargo','members_across_schedules','after_clones','targets','missing','early']).to_csv(R/'integrity.csv',index=False)
 qa=json.loads((G/'results/gate01G.json').read_text())['controls']
 (R/'gate01I.json').write_text(json.dumps(dict(stage='ALFY-01I',diagnostic='ALFY-02D EXPERIMENTAL',adv21=1000000,controls=qa,certified=0,required=12,
   allow_02=False,allow_03=False,independent=False,additional_quarantine_USA=EXTRA,independent_intraday_TR_EU=False),indent=2)+'\n')
if __name__=='__main__':audit()
