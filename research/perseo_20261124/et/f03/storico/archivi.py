"""Eseguire su copie controllate: python archivi.py directory_zip directory_ricalcolo_ET175 > archivi.csv
La seconda directory contiene i risultati rigenerati da et175/replica.py.
"""
import numpy as np,pandas as pd,sys,zipfile,io,hashlib,gzip,csv
from pathlib import Path
src=Path(sys.argv[1]);work=Path(sys.argv[2])
def sha(b):return hashlib.sha256(b).hexdigest()
def get(key):
 p=src/('Perseo_'+key+'.zip')
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 out.writerow([key,'archivio',p.name,'','',h])
 return zipfile.ZipFile(p)
def check(k,desc,a,b,tol):
 d=np.abs(np.asarray(a)-np.asarray(b))
 assert d.size and np.isfinite(d).all(),desc
 out.writerow([k,'scarto',desc,d.size,float(np.max(d)),int(np.sum(d>tol))])
def read(z,path):return pd.read_csv(io.BytesIO(z.read(path)),compression='gzip' if path.endswith('gz') else None)
out=csv.writer(sys.stdout,lineterminator='\n');out.writerow(['scheda','tipo','prova','numero','max_assoluto','impronta_o_scostamenti'])
e=get('ET175')
for file in ['inputs','frozen','match','outputs']:
 items=e.read('et175/'+file+'.sha256').decode().splitlines();bad=0
 for line in items:
  sig,p=line.split('  ',1)
  bad+=int(sha((work/p).read_bytes())!=sig)
 out.writerow(['ET175','SHA-256',file,len(items),'',bad])
s=(work/'et175/scores.csv').read_bytes()
assert s==e.read('et175/scores.csv')
out.writerow(['ET175','file','scores.csv ('+str(len(s))+' byte)',len(s.splitlines())-1,'',sha(s)])
a=pd.read_csv(work/'et175/accounts.csv').set_index(['m','arm','sc'])
for area in ('EU','TR','USA'):
 n=pd.read_csv(work/('et175/nav_'+area+'.csv.gz'));n=n[n.date>='2024-01-01']
 groups=n.groupby(['arm','scenario'],sort=False)
 z=groups.nav.agg(['first','last'])
 y=(pd.to_datetime(groups.date.last())-pd.to_datetime(groups.date.first())).dt.days/365.2425
 exp=a.loc[area].reindex(z.index)
 check('ET175',area+' CAGR dal NAV',np.expm1(np.log(z['last']/z['first'])/y),exp.cagr,1e-10)
 check('ET175',area+' DD dal NAV',groups.nav.apply(lambda v:(v/v.cummax()-1).min()),exp.maxdd,1e-10)
b=get('EQ19B');c=get('EQ19C')
for key,z,base in [('EQ19B',b,'work/eq19/'),('EQ19C',c,'work/eq19c/')]:
 keys=['versione','strategia','j','scenario'];u=read(z,base+'conto.csv.gz').set_index(keys,verify_integrity=True).sort_index()
 m=read(z,base+'conto_mesi.csv.gz').set_index(keys,verify_integrity=True).sort_index().drop(columns='paniere')
 assert m.index.equals(u.index)
 g=(pd.to_datetime(m.columns[-1])-pd.to_datetime(m.columns[0])).days/365.2425
 check(key,'CAGR da saldi mensili',np.expm1(np.log(m.iloc[:,-1]/m.iloc[:,0])/g),u.cagr,1e-10)
 check(key,'capitale da saldi mensili',m.iloc[:,-1],u.finale,1e-7)
 if key=='EQ19B':
  o=read(z,'work/orig19/conto.csv.gz').set_index(keys,verify_integrity=True).sort_index()
  for a1,b1 in [('V350','R149'),('V313','H149'),('ORD','H149'),('U109','U109'),('HL','HL')]:
   cols=['cagr','dd','ordini','finale','costi']
   aa=u.xs(a1,level=1)[cols];bb=o.xs(b1,level=1)[cols]
   assert aa.index.equals(bb.index)
   check('EQ19','EQ19B '+a1+' contro '+b1,aa,bb,1e-7)
 if key=='EQ19C':
  for ln in c.read('work/eq19c/input.sha256').decode().splitlines():
   sig,k=ln.split('  ',1)
   if 'eq19/conto' in k and k.endswith('csv.gz'):
    data=b.read('work/'+k);assert sha(data)==sig
    out.writerow([key,'dipendenza',k,len(gzip.decompress(data).splitlines())-1,'',sig])
  day=read(c,'work/tmp19c/giorni.csv').iloc[:,1:]
  test=[u.loc['EQ17',q.split('_')[0],90,q.split('_')[1]].dd for q in day]
  check(key,'DD da saldi giornalieri',(1-day/day.cummax()).max(),test,1e-9)
  z=read(c,'work/eq19c/contrasti.csv');actual=[]
  for t in z.itertuples():
   h=u.xs(('EQ17',t.scenario),level=(0,3)).cagr.unstack(0);v=h.CASSA-h[t.contro]
   actual.append(v.loc[90] if t.perimetro=='catalogo' else v.loc[:89].median())
  check(key,'differenze appaiate',actual,z.differenza,1e-10)
w=get('W09');q=get('W13');p='W09/ridge_full.csv.gz';rows=read(w,p)
h=next(t.split()[0] for t in q.read('W13/fonti.sha256').decode().splitlines() if p in t)
out.writerow(['W13','richiesto',p,'','',h]);out.writerow(['W09','reperito',p,len(rows),'',sha(w.read(p))])
out.writerow(['W09','date','maturazioni non anteriori',len(rows),'',int((~(pd.to_datetime(rows.last_maturity)<pd.to_datetime(rows.month))).sum())])
e=get('ET202B');p='et202b/diagnosi.py';s=e.read(p)
assert sha(s)==next(t.split()[0] for t in e.read('et202b/SHA256SUMS').decode().splitlines() if p in t)
out.writerow(['ET202B','file','diagnosi.py ('+str(len(s))+' byte)','','',sha(s)])
a=read(e,'et202b/out/metriche.csv').set_index(['conto','variante','modello','gruppo','scenario'])
for k in ('L','P','D2_TR','D2_USA','D2_EU'):
 z=np.load(io.BytesIO(e.read('tmp202b/'+k+'.npz')),allow_pickle=False)
 nav=z['nav'][z['pointers']] if k.startswith('D2') else z['nav']
 start=z['mesi'][24];v=nav[...,start:];d=pd.DatetimeIndex(z['dates'])
 r=np.diff(np.log(nav[...,z['mesi'][24:]]),axis=-1);r=np.expm1(r)
 yr=(d[-1]-d[start]).days/365.2425;g=np.expm1(np.log(v[...,-1]/v[...,0])/yr)
 dd=(1-v/np.maximum.accumulate(v,axis=-1)).max(-1)
 sh=r.mean(-1)*np.sqrt(12)/r.std(axis=-1,ddof=1);so=r.mean(-1)*np.sqrt(12)/np.sqrt((np.minimum(0,r)**2).mean(-1))
 vals=np.stack([g,dd,sh,so],axis=-1).reshape(3,91,3,4,4)
 if k.startswith('D2'):
  y=z['y']
  check('ET202B',k+' CAGR nativi',g,y[...,9],1e-10)
  check('ET202B',k+' DD nativi',dd,y[...,10],1e-10)
 for j,label in enumerate(['cagr','calo','sharpe','sortino']):
  expect=[];actual=[]
  for (model,rule,basket,sc),row in a.loc[k].iterrows():
   value=vals['ARB'.index(model),:,['UNICA','UO','X'].index(rule),['base','costo','ritardo','congiunto'].index(sc),j]
   expect.append(row[label]);actual.append(value[-1] if basket=='catalogo' else np.median(value[:-1]))
  check('ET202B',k+' '+label+' aggregati',actual,expect,1e-8)
