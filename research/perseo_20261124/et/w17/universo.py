"""Verifica degli ingressi, classificazione per anzianità e divisioni preregistrate."""
import sys,re,hashlib
from pathlib import Path
from zipfile import ZipFile
import numpy as np,pandas as pd
B=Path('W17');P=B/'privato';P.mkdir(exist_ok=True)
sys.path.insert(0,'D2/et182')
import select182 as sel
AREE=['TR','USA','EU']
C=[];summary=[]
for m in AREE:
 a=sel.metadata(m).reset_index()
 with np.load(sel.F/'corrette'/f'{m}.npz') as raw:
  np.testing.assert_array_equal(a.ticker,raw['names'])
  days=pd.DatetimeIndex(raw['dates'])
  cl=raw['close'];valid=(cl>0)&np.isfinite(cl)
  a['prima']=pd.Series(days[valid.argmax(0)]).where(valid.any(0))
  a['ultima']=pd.Series(days[len(days)-1-valid[::-1].argmax(0)]).where(valid.any(0))
 b=pd.read_csv('W10/universi_dettaglio.csv.gz').query('area==@m').set_index('voce').loc[a.ticker]
 a['listing']=pd.to_datetime(b.inizio_xetra.to_numpy())
 if m=='TR':assert (a.prima.dropna()>=a.listing[a.prima.notna()]).all()
 a['indice']=a.family.str.split(' | ',regex=False).str[0].str.lower().str.replace(r'\s+',' ',regex=True).str.strip()
 a['vecchio']=a.prima<'2024-01-01'
 a['coorte']=np.select([a.prima.isna(),a.vecchio,a.indice.isin(a.indice[a.vecchio])],['assente','precedente','indice_precedente'],'indice_recente')
 cand=set(pd.concat([pd.read_csv(x,usecols=['ticker']) for x in sorted((sel.F/'project/u76/results'/m).glob('CANDIDATI_*.csv.gz'))]).ticker)
 summary.append([m,len(a),a['isin'].isna().sum(),a.family.nunique(),a.indice.nunique(),a.prima.notna().sum(),int(a.vecchio.sum()),(a.coorte=='indice_precedente').sum(),(a.coorte=='indice_recente').sum(),a.loc[a.coorte=='indice_recente','indice'].nunique(),len(cand),len(cand-set(a.ticker)),a.ultima.max().date()])
 C.append(a)
df=pd.concat(C,ignore_index=True)
pd.DataFrame(summary,columns='area linee senza_isin famiglie indici_locali con_prezzi precedenti arrivi_indice_precedente arrivi_indice_recente indici_recenti chiavi_U76 U76_extra fine_pannello'.split()).to_csv(B/'copertura.csv',index=False)
# I collegamenti restano fissi e non usano le performance.
parent=np.arange(len(df))
def root(j):
 while j!=parent[j]:j=parent[j]
 return j
for col in ['isin','symbol','indice']:
 for ids in df.groupby(col,sort=False).indices.values():
  for j in ids[1:]:parent[root(j)]=root(ids[0])
df['gruppo17']=[root(i) for i in range(len(df))]
for col in ['isin','symbol','indice','family']:
 assert df.groupby(col).gruppo17.nunique().max()==1
# Bilanciamento multidimensionale. Ogni divisione riparte da zero.
z=pd.get_dummies(df.market+'_'+df.macro+'_'+df.vecchio.astype(str),dtype=int)
z=pd.concat([z,pd.get_dummies(df.market,dtype=int)*2],axis=1)
mat=z.groupby(df.gruppo17).sum();w=mat.to_numpy();R=[];H=[]
for seed in range(17001,17016):
 rng=np.random.default_rng(seed);v=np.zeros(w.shape[1]);sign=np.zeros(len(w))
 for i in rng.permutation(len(w)):
  t=v@w[i];k=-np.sign(t) if t else rng.choice([-1,1])
  v+=k*w[i];sign[i]=k
 a=df.gruppo17.map(pd.Series(sign,index=mat.index)).to_numpy()>0
 for side,sel0 in [('A',a),('B',~a)]:
  key=str(seed-17000).zfill(2)+side;df[key]=sel0
  for m in AREE:
   g=df[sel0&(df.market==m)]
   H.append([key,m,len(g),g.gruppo17.nunique(),g.vecchio.sum(),hashlib.sha256(('\n'.join(sorted(g.ticker))+'\n').encode()).hexdigest()])
  assert not set(df.gruppo17[sel0])&set(df.gruppo17[~sel0])
  for col in ['isin','symbol','indice']:assert not set(df[col][sel0].dropna())&set(df[col][~sel0].dropna())
df.to_csv(P/'universo.csv',index=False)
pd.DataFrame(H,columns='gruppo area strumenti componenti pre2024 impronta'.split()).to_csv(B/'divisioni.csv',index=False)
with ZipFile(sys.argv[1]) as z:
 x=pd.read_csv(z.open('OLC108/data/UNIVERSE_COVERAGE.csv'))
assert x['isin'].is_unique
tr=df[df.market=='TR'];eu=df[df.market=='EU']
old=pd.read_csv(sel.F/'project/u64/results/CATALOGO_TR.csv')
for name,sub in [('OLC108',x),('OLC108_ammessi',x[x.admitted]),('U64',old),('U64_ammissibili',old[old.status=='AMMISSIBILE'])]:
 extra=sub[~sub['isin'].isin(df['isin'].dropna())]
 R.append([name,len(sub),len(extra),extra['isin'].isin(old['isin']).sum(),extra['isin'].isin(x.loc[x.admitted,'isin']).sum(),0])
 if name=='OLC108_ammessi':
  extra[['isin','symbol','catalogue_name','listing_first_date','universe_status']].to_csv(P/'verifica_extra.csv',index=False)
pd.DataFrame(R,columns='fonte linee fuori_U91_per_isin extra_gia_U64 extra_gia_OLC108_ammessi extra_con_filiera_completa'.split()).to_csv(B/'candidati.csv',index=False)
print('ISIN TR/EU condivisi',len(set(tr['isin'])&set(eu['isin'])))
print('TR inizio negoziazione dal 2024',sum(tr.listing>='2024-01-01'),'con prezzo',sum((tr.listing>='2024-01-01')&tr.prima.notna()))
print('TR arrivi prequotati',sum((tr.prima>='2024-01-01')&(tr.listing<'2024-01-01')))
print('Componenti complessive',df.gruppo17.nunique())
print(df.groupby(['market','coorte']).size())
