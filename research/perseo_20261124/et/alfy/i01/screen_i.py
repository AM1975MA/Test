"""Retrospective diagnostic quarantine. Not a complete classification of economic leverage."""
RISK_GROUPS={
 'two_exposures':['BTGD','NTSI','NTSX'],
 'options_on_levered':['TSYY','NVYY'],
 'overlay_or_long_short':['BTAL','CSM','MAXI','SPBC','SPD','SPUC','SPYC'],
 'risk_budget_or_managed_futures':['ALLW','RPAR','FMF','FFUT','WTMF']}
EXTRA=[k for v in RISK_GROUPS.values() for k in v]
if __name__=='__main__':
 from replay_i import *
 ready();green()
 assert pg.audit(False)>0
 pool=O.parent/'screen'
 pool.mkdir(exist_ok=True)
 pg.P=pool
 p=pg.add_features(pg.load(True))
 banned=p['ids'].isin(['FRAK','BTF','WBND','FFR']+EXTRA)
 assert banned.sum()==len(EXTRA)+4
 for k in ['ready','stress']:
  p[k]&=(p['adv']>=1e6)&(p['check_adv']>=1e6)
  p[k][:,banned]=False
 for module in [builder,model]:module.P=pool
 builder.make(p,'USA')
 del p
 gc.collect()
 log=[];scores=[];miss=[]
 model.runs('USA',log,miss,scores)
 a=pd.DataFrame(log)
 assert (a.max_label+a.H<a.first_test).all()
 a.to_csv(R/'screen_folds.csv',index=False)
 print('refit done',len(a),flush=True)
