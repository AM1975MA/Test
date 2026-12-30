from core_m import *
from gate_m import state
assert state()['status']=='STOP_NOISE'
df=pd.concat([pd.read_csv(R/'noise.csv').assign(sample='original'),pd.read_csv(R/'confirmation.csv')])
df['stop']=df.holm<.05
df.to_csv(R/'Alfy_01M.csv',index=False)
data={'test':df,'attr':pd.read_csv(R/'attribution.csv'),'cov':pd.read_csv(R/'coverage.csv')}
data={k:json.loads(v.to_json(orient='records',double_precision=12)) for k,v in data.items()}
(R/'Alfy_01M.html').write_text(Path('template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))
