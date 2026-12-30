from common_k import *
from confirm_k import confirm
from engine_k import methods
def export():
 confirm()
 def read(label):return pd.read_csv(R/(label+'.csv'))
 gate=json.loads((J/'results/gate01J.json').read_text())
 assert gate['certified']==0 and not gate['allow_02'] and not gate['allow_03']
 data=read('history_contrast')
 main=data[data.period.eq('all')&data.pair.eq('CP-MP')]
 other=data[data.period.eq('all')&~data.pair.eq('CP-MP')]
 gate={k:gate[k] for k in ['controls','required','certified','allow_02','allow_03','adv21','independent','additional_quarantine_USA','fills','verified_execution_costs','n_rows']}
 gate.update(stage='ALFY-01K',diagnostic='ALFY-02F EXPERIMENTAL',signal_comparison='CP-MP',primary=len(main),passed_primary=int((main.holm<.05).sum()),secondary=len(other),passed_secondary=int((other.holm_other<.05).sum()),extension='retrospective, closed cohort, not prospective',cut='2026-11-02',last_data='2026-12-29',validated_cost_replacement=False,executable=False)
 (R/'gate01K.json').write_text(json.dumps(gate,indent=2)+'\n')
 hist=pd.read_parquet(P/'history_daily.parquet')
 vals=[]
 for key,y in hist.groupby(KEY):
  d=y.pivot(index='sid',columns='method',values='net').dropna()
  for a,b in [('A','M'),('CP','MP'),('AP','A'),('C','A'),('CP','C'),('MP','M'),('AP','MP')]:
   v=dict(zip(KEY,key));v.update(pair=a+'-'+b,**stats(d[a]-d[b]))
   vals.append(v)
 common=pd.DataFrame(vals)
 common.to_csv(R/'same_dates.csv',index=False)
 result=main[KEY+['scheduled','n','gross','cost','mean','t','p','lo','hi','holm','hit']].rename(columns={'mean':'net_CP_MP','n':'dates_CP_MP','gross':'gross_CP_MP','cost':'cost_CP_MP'})
 def add(d):
  nonlocal result
  result=result.merge(d,on=KEY,validate='1:1')
 for label,q in [('same',common),('history',data[data.period.eq('all')]),('y2022_24',data[data.period.eq('2022-24')]),('y2026',data[data.period.eq('2026')])]+[(s,read(s+'_contrast')) for s in ['new','repaired','corrected']]:
  for pair in (['AP-A','A-M','AP-MP','C-A','CP-C','MP-M'] if label=='history' else ['CP-MP','AP-A','AP-MP']):
   col=label+'_'+pair.replace('-','_')
   y=q[q.pair==pair]
   add(y[KEY+['n','mean']].rename(columns={'n':col+'_n','mean':col}))
 a=read('history_metrics')
 for k in methods:
  col=['changes','net','complete','groups']
  add(a[(a.method==k)&(a.period=='all')][KEY+col].rename(columns={s:s+'_'+k for s in col}))
 u=read('history_ic')
 for k in ['A','M','C','C_order']:
  add(u[u.period.eq('all')&u.score.eq(k)][KEY+['mean','t']].rename(columns={'mean':'ic_'+k,'t':'ic_t_'+k}))
 b=read('history_costs')
 for x in [.5,2,3]:
  add(b[b.pair.eq('CP-MP')&b.spread_x.eq(x)&b.fee_pb.eq(10)][KEY+['mean']].rename(columns={'mean':'spread_x'+str(x).replace('.','_')}))
 result=result.assign(adv21_min=1000000,allow_02=False,allow_03=False).sort_values(['view','H','market'])
 assert len(result)==12
 result.to_csv(R/'Alfy_01K.csv',index=False,float_format='%.10g')
 result.to_json(R/'Alfy_01K.json',orient='records',indent=2)
 print(result[KEY+['net_CP_MP','same_CP_MP','history_AP_A','new_CP_MP','corrected_CP_MP','corrected_AP_A','corrected_AP_MP']].round(2).to_string(index=False))
if __name__=='__main__':export()
