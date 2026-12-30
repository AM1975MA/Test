from common_k import *
def render():
 s=Path('template.html').read_text()
 def read(label):return pd.read_csv(R/(label+'.csv'))
 tables=dict(rows=read('Alfy_01K'),quotes=read('spread_test').query("subset=='all'"),fixed=read('fixed_spread_test').query("subset=='all'"),attr=read('attribution'),pairs=read('history_contrast').query("period=='all'"))
 for name,x in tables.items():s=s.replace('@'+name+'@',x.to_json(orient='records',double_precision=8))
 (R/'Alfy_01K.html').write_text(s)
if __name__=='__main__':render()
