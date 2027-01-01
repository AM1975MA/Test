from tabelle import *
a,b=tables()
x=read('rientro_E');y=read('mesi_E')
def addkey(d,e=False):
    d=d.copy()
    d['id']=d.area+'|'+d.scenario+'|'+d.ingresso+'|'+d.regola+'|'+(d.esecuzione.astype(str) if e else 'base')
    return d
v=pd.concat([addkey(a),addkey(x,True)]).set_index('id')
w=pd.concat([addkey(b),addkey(y,True)])
assert v.index.is_unique and len(v)==1848 and len(w)==1848*22
cols=['saldo','vsZ','vsI','dd','stallo','ordinari','vsF8ord','ord_sotto','picchi','sotto','n','minimo','rigoroso','cambi','proprio_n','proprio_sotto','vsZmod','sotto_Zmod']
q=v[cols].round(9).to_json(orient='index',double_precision=10)
parts={};sc={}
for name,df in addkey(b).groupby('id',sort=False):
    m,s,k,g,_=name.split('|')
    if s=='c2':parts[k+'|'+g]=df.loc[:,['durata']].durata.to_list()
    sc[name]=df[['durata','apertura']].fillna('').values.tolist()
for name,df in w.groupby('id',sort=False):
    assert len(df)==22
    if name.endswith('|base'):continue
    sc[name]=sc[name.rsplit('|',1)[0]+'|base']
w=w.sort_values(['id','mese'])
mcols=['r_pct','Z_pct','vsZ_pp','vsF8_pp','forte','proprio']
records=w[mcols].round(8).to_numpy().reshape(-1,22,len(mcols))
ms={}
for key,vals in zip(sorted(v.index),records):
    assert abs(vals[0,0]-vals[0,1]-vals[0,2])<1e-6
    ms[key]=[list(row[:4])+list(map(int,row[4:]))+date for row,date in zip(vals,sc[key])]
def dump(v):return json.dumps(v,allow_nan=False,ensure_ascii=False,separators=(',',':'))
data='const D='+q+',M='+dump(ms)+',months='+dump(sorted(b.mese.unique()))+';'
template=(root/'pagina.html').read_text()
Path(sys.argv[1]).write_text(template.replace('/*DATA*/',data))
