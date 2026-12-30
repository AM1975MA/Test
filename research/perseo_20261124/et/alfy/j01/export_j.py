from common_j import *
from confirm_j import verified
def run():
 verified()
 s=pd.read_csv(R/'rotation.csv')
 t=pd.read_csv(R/'clusters.csv')
 keys=KEY+['period']
 daily=pd.read_csv(R/'coverage.csv')
 a=s.merge(t[keys+'dates ic ic_t ic_holm ic_hit between within within_holm gap_holm ew_in ew_out peer_share selection selection_holm single_asset'.split()],on=keys,validate='1:1')
 a['increment_var']=a.paired_var-a.paired_var_m
 a['increment_fee']=a.paired_cost-a.paired_cost_m-a.increment_var
 a['proxy_break_even']=np.where(a.increment_var.abs()>1.e-6,(a.gross_delta-a.increment_fee)/a.increment_var,np.nan)
 a['adv21_minimum']=1000000
 a['allow_02']=a['allow_03']=False
 b=a[a.period=='all'].drop(columns='period').merge(daily[daily['sample']=='universe'][KEY+'n min_adv missing_return missing21 extended_missing max_window unverified_name'.split()],on=KEY,validate='1:1')
 b.to_json(R/'Alfy_01J.json',orient='records',indent=2,double_precision=12)
 b.to_csv(R/'Alfy_01J.csv',index=False)
 old=json.loads((ROOT/'results/gate01I.json').read_text())
 gate={k:old[k] for k in ['controls','required','certified','allow_02','allow_03','adv21','independent','additional_quarantine_USA']}
 gate.update(stage='ALFY-01J',diagnostic='ALFY-02E EXPERIMENTAL',fills=False,verified_execution_costs=False,venue_validation='partial',new_holdout=False,passed_relative_after_holm=int(((b.holm<.05)&(b.delta>0)).sum()),within_significant=int((b.within_holm<.05).sum()),n_rows=int(b.n.sum()),stageI_manifest=digest(ROOT/'SHA256.txt'))
 (R/'gate01J.json').write_text(json.dumps(gate,indent=2)+'\n')
 ref=[]
 for m in MARKETS:
  ic=pd.read_csv(ROOT/'results'/('screen_signal.csv' if m=='USA' else 'signal.csv'))
  sr=pd.read_csv(ROOT/'results/flex.csv')
  sr=sr[(sr.period=='all')&(sr.market==m)&(sr.panel==('screen' if m=='USA' else 'frozen'))]
  ref.append(sr[KEY+['top_n','compared','top_net','net_vs_mom','gross_vs_mom']].merge(ic[KEY+['n','mean','between_cluster','within_cluster']],on=KEY,validate='1:1'))
 pd.concat(ref,ignore_index=True).to_csv(R/'control_I.csv',index=False)
 a.to_json(P/'dashboard.json',orient='records',double_precision=10)
if __name__=='__main__':run()
