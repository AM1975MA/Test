from pathlib import Path
import pandas as pd,numpy as np,json
O=Path('op1/out');P=Path('priv')
def read(k,root=O):return pd.read_csv(root/(k+'.csv'))
def values(x):
    return json.loads(x.round(6).to_json(orient='records',force_ascii=False))
z=read('universi').query("universo!='cap'").copy()
z=z.merge(read('limiti')[['area','universo','mese','misurati','solo_misurati','massimo_uscite']],on=['area','universo','mese'])
z=z.merge(read('segnale')[['area','mese','ampiezza','difesa','chiusura']],on=['area','mese'])
w=read('universi_nomi',P).query("tipo in ['liquidi','gruppi']")
for i in [1,2]:
    c=w[w.rango==i][['area','mese','tipo','simbolo','indice','netto']].copy();c.columns=['area','mese','universo','nome'+str(i),'tema'+str(i),'r'+str(i)]
    z=z.merge(c,on=['area','mese','universo'],how='left')
a=read('fissi_estesi').merge(read('fissi_estesi_nomi',P),on=['area','periodo'])
v=read('conti');p=read('prima').rename(columns={'metodo':'regola'});p['regola']='A'+p.regola
v=pd.concat([v,p])[['area','sc','periodo','regola','tot','ordinari','picchi','dd']]
d=read('difesa').query("sc=='c1' and scelta=='Cassa'")[['mese','mese_alt','tot23','ord23','tot']]
s=read('isolati')
s=s.sort_values(['area','mese','nel_mese'],ascending=[True,True,False]).drop_duplicates(['area','mese'])[['area','mese','regola','nel_mese','tot23','ord23','tot']]
data=dict(months=values(z),years=values(a),rules=values(v),cash=values(d),single=values(s))
s=Path('op1/modello.html').read_text().replace('$$DATA$$',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
dest=Path('/mnt/data/OP1/Perseo_OP1.html');dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(s)
