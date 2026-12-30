from core import *
q={}
for k,n in [('main','Alfy_01L'),('ic','attribution'),('inf','influence'),('common','ic_common'),('year','years'),('time','timing'),('spr','spread_floor'),('sub','subperiods')]:
 a=pd.read_csv(R/(n+'.csv'))
 if k=='time':a=a[(a['sample']=='all')&(a.policy=='A')]
 if k=='sub':a=a[a.period=='through_2025']
 q[k]=json.loads(a.to_json(orient='records',double_precision=8))
(R/'Alfy_01L.html').write_text(Path('template.html').read_text().replace('__DATA__',json.dumps(q,separators=(',',':'))))
