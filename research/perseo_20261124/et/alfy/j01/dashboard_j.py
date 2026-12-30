from common_j import *
from confirm_j import verified
def run():
 verified()
 s=Path('template.html').read_text()
 def rows(name,cond):
  x=pd.read_csv(R/(name+'.csv'))
  return x[cond(x)].to_json(orient='records',double_precision=8)
 data=dict(A=(P/'dashboard.json').read_text(),Q=rows('quotes',lambda x:x.slot.eq('ALL')&x.day.eq('ALL')),G=rows('sensitivity',lambda x:x.scenario.eq('resize')),D=rows('recovery',lambda x:x.group.isin(['strict8','recovered'])))
 for k,v in data.items():s=s.replace('@@'+k+'@@',v)
 assert '@@' not in s
 (R/'Alfy_01J.html').write_text(s)
if __name__=='__main__':run()
