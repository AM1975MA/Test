"""Exploratory static tags. Does not update the walk-forward results."""
import sys,re
from pathlib import Path
import pandas as pd,numpy as np
import categories
old=categories.classify
def tags(m,names):
 out=pd.Series(old(m,names),index=names)
 if m=='USA':
  for k,v in dict(finance='KBE KRE XLF KIE',tech='FDN XLK XSD',health='XBI XLV IHI',industrials='ITA IYT XLI',consumer='XRT XLY',materials='XLB',energy='XLE',utilities='XLU',staples='XLP',real_estate='IYR VNQ',asset_oil='USO USL DBO BNO',asset_metals='IAU GLD SLV PPLT PALL',asset_grain='CORN DBA',asset_gas='UNG').items():
   out.loc[out.index.isin(v.split())]=k
 if m=='TR':
  cat=pd.read_csv('inspect/inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin')
  rules=dict(tech=r'semiconductor|\btech\b|technology|software|cyber|digital security|data privacy|artificial intelligence|ai & big data|cloud computing|digitalisation|information tech|internet',clean_energy=r'solar|hydrogen|clean energy|new energy|renewable|alternative energy|future energy|wind energy',miners=r'min(ing|ers)|gold producers|gold bugs|basic resources|metals & mining',materials=r'materials|chemicals',health=r'health|biotech|pharma|medical',consumer=r'consumer discretionary|automobiles|retail|travel & leisure|luxury',staples=r'consumer staples|food (and|&) beverage|personal & household',communication=r'communication services|telecom|\bmedia\b',real_estate=r'property|real estate|\breit',energy=r'energy|oil (and|&) gas|midstream',industrials=r'industrials|aerospace|defence|defense|construction',utilities='utilities',finance=r'banks|financials|financial services|insurance',blockchain='blockchain|crypto')
  for t,row in cat.reindex(names).iterrows():
   if out[t]!='-':continue
   for text in [row.broker_name,row['index']]:
    text=str(text).lower()
    if re.search(r'\bbond|treasur|fixed income|corporate debt|oil futures|commodity|physical |leveraged|inverse|covered call',text):break
    hits=[k for k,v in rules.items() if re.search(v,text)]
    if 'clean_energy' in hits and 'energy' in hits:hits.remove('energy')
    if 'miners' in hits:hits=['miners']
    if 'blockchain' in hits:hits=['blockchain']
    if len(hits)==1:out[t]=hits[0]
    if hits:break
 out.rename_axis('ticker').rename('tag').to_csv('et163/retro/tags_'+m+'.csv')
 return out.to_numpy()
categories.classify=tags
sys.argv+=['all','catalog']
src=Path('et163/run.py').read_text().replace("'et163/all'","'et163/retro'").replace("J['unassigned']=actual","J['label_check']=0.;J['unassigned']=actual").replace("record[typ+'_n']=len(peers)","""record[typ+'_n']=len(peers)
     if typ=='catalog':
      record['covered']=wt[np.isfinite(G)].sum()
      fac=np.log1p(actual[i:j])/np.where(actual[i:j]==0,1,actual[i:j]);fac[actual[i:j]==0]=1
      record['common']=100*(fac*wt*np.nan_to_num(G)).sum()/y
      record['specific']=100*(fac*wt*np.where(np.isfinite(G),target-M-G,0)).sum()/y
      record['unknown']=100*(fac*wt*np.where(np.isfinite(G),0,target-M)).sum()/y""")
exec(compile(src,'et163/run.py','exec'))
for m in ['USA','EU','TR']:
 p=Path('et163/retro')
 d=pd.read_csv(p/f'daily_{m}.csv');b=pd.read_csv(f'et163/all/daily_{m}.csv')
 assert d[b.columns[~b.columns.str.startswith('catalog')]].equals(b.loc[:,~b.columns.str.startswith('catalog')])
 l=pd.read_csv(p/f'legs_{m}.csv')
 t=l.groupby('sector')[['days','covered','common','specific','unknown']].sum()
 t[['days','covered']]*=100/d.weight.sum()
 for k,r in zip(['common','specific','unknown'],['catalog_log','catalog_res_log','catalog_unknown_log']):
  assert np.isclose(t[k].sum(),100*d[r].sum()/4.829667960327727,atol=1e-6)
 t.to_csv(p/f'sectors_{m}.csv')
 print(m,t.round(2),t.sum().round(2))
