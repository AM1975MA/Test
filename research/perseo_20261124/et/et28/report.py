from core import O,HOME
import pandas as pd,json
def data(f):return pd.read_csv(O/(f+'.csv'))
def encode(df):return json.loads(df.to_json(orient='records',double_precision=8))
d={f:encode(data(f)) for f in ['frontiera','annuali','costi_fissi','esecuzione','errore']}
d['var']=encode(data('adattive').query('not cluster'))
d['risk']=encode(data('rischio').query('limit=="coppia"'))
d['months']=encode(data('mesi').query('not cluster and scenario=="base"'))
d['opt']=encode(data('liberi').query('scenario=="base"'))
d['plans']=encode(data('composizioni').query('mi>=24'))
page=(HOME/'modello.html').read_text().replace('/*DATA*/',json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('</','<\\/'))
(HOME.parent/'Perseo_Diversificazione_ET28-31.html').write_text(page)
