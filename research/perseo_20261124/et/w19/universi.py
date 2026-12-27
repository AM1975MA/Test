"""Fissa le esclusioni prima della valutazione. Le X sono solo diagnosi ex post."""
from pathlib import Path
import numpy as np,pandas as pd,sys,re,itertools
sys.path.insert(0,'W10')
import conto
W=Path('W19/privato');src=Path('W17/privato')
gr=['FULL']+[f'{j:02}{c}' for j in range(1,16) for c in 'AB']
a=pd.read_csv(src/'universo.csv',keep_default_na=False)
us={'salute':'IHI XBI XLV','finanza':'KBE KRE XLF KIE','energia':'XLE BNO USO UNG DBO USL','industria':'IYT XLI ITA','tecnologia':'XLK FDN XSD','consumi':'XLY XLP XRT','utilities':'XLU','immobiliare':'IYR VNQ','materiali':'XLB CPER DBB','metalli_preziosi':'GLD IAU SLV PPLT PALL','agricoltura':'DBA CORN'}
pat={
'metalli_preziosi':'gold|silver|precious metal|platinum|palladium|oro fisico',
'energia_pulita':'hydrogen|clean energy|renewable|solar|wind energy|green energy|alternative energy|new energy',
'energia':r'energy|natural gas|oil gas|crude|uranium|\bwti\b|petrol|gas naturale',
'tecnologia':'semiconductor|technology|technologies|information tech|robotics|artificial intel|digital|cyber|internet|cloud|automation|blockchain|computing|software|nasdaq 100 technology',
'finanza':'banks|banking|financial|insurance|fintech|banche|assicurazioni',
'salute':'health|pharma|biotech|medical|genom',
'immobiliare':r'real estate|property|\breit',
'industria':'industrial|transport|defen[cs]e|aerospace|construction|infrastructure|logistics',
'consumi':'consumer|auto|retail|travel|leisure|food|household|luxury',
'comunicazioni':'communication|telecom|media',
'utilities':'utilities|water',
'materiali':'materials|basic resources|chemicals|metals|copper|mining|miners|steel|lithium',
'agricoltura':'agriculture|agribusiness|agricultural'}
def sector(r):
 if r.market=='USA':return next((k for k,v in us.items() if r.ticker in v.split()),'')
 if re.search(r'goldman sachs|intermediate|ex financials|ex reits|dow jones industrial average|infrastructure capital preferred',r.indice):return ''
 if 'biotech' in r.indice:return 'salute'
 return next((k for k,v in pat.items() if re.search(v,r.indice)),'')
a['settore']=a.apply(sector,axis=1)
a[['market','ticker','indice','gruppo17','settore']].to_csv(W/'settori.csv',index=False)
out=[];ranks=[];U={}
for m in ['TR','USA','EU']:
 t=a[a.market==m].reset_index(drop=True)
 q=conto.carica(m);d=pd.DatetimeIndex(q['dates']);mo=np.flatnonzero(~d.to_period('M').duplicated())
 op,_,_,_,_,_,div=conto.griglia(m,m=='TR')
 assert str(d[mo[47]].date())[:7]=='2023-12'
 for g in gr:
  z=np.load(src/g/(m+'_conti.npz'))
  keep=t[g].to_numpy(bool) if g!='FULL' else np.ones(len(t),bool)
  U[g+'_'+m+'_B']=keep
  for post in (False,True):
   st,en=(mo[48],mo[82]) if post else (mo[27],mo[47])
   o=z['G_ord' if post else 'ordini_R10_UNICA'];o=o[o['day']<en]
   assert o['day'].min()>=st and keep[o['id']].all()
   pnl=np.zeros(len(t));used=np.unique(o['id'])
   np.add.at(pnl,o['id'],o['qty']*(op[en,o['id']]-o['price'])-o['fee'])
   if div is not None:
    for r in o:pnl[r['id']]+=r['qty']*div[int(r['day'])+1:en+1,r['id']].sum()
   expect=z['G' if post else 'interno_R10_UNICA'][en-st]-10000
   assert abs(pnl.sum()-expect)<1e-6
   for typ,col in ([('X','ticker')] if post else [('E','ticker'),('F','gruppo17'),('S','settore')]):
    labels=t[col].astype(str)
    score=pd.Series(pnl[used],index=labels.iloc[used]).groupby(level=0).sum().drop('',errors='ignore').sort_values(ascending=False,kind='stable')
    top=score.index[:3].tolist()
    if len(top)<3:
     assert typ=='S'
     top+=sorted(set(labels[keep&(t.prima<'2023-12-01')&(t.prima!='')])-set(top)-{''})[:3-len(top)]
    assert len(top)==3,(m,g,typ,top)
    for i,k in enumerate(top):
     ranks.append([g,m,typ,i+1,k,score.get(k,0),k in score.index,d[en].date(),len(used)])
    for n in range(1,4):
     for inds in itertools.combinations(range(3),n) if typ in ['E','X'] else [range(n)]:
      tag=typ+''.join(str(i+1) for i in inds)
      omit=keep&labels.isin([top[i] for i in inds]).to_numpy()
      new=keep&~omit
      assert omit.sum()>=n and new.sum()>10
      U[g+'_'+m+'_'+tag]=new
      out.append([g,m,tag,n,omit.sum(),keep.sum(),new.sum(),','.join(t.ticker[omit]),d[en].date(),int(post)])
np.savez_compressed(W/'universi.npz',**U)
pd.DataFrame(out,columns='gruppo area scenario livello rimossi prima dopo nomi taglio retro'.split()).to_csv(W/'universi.csv',index=False)
pd.DataFrame(ranks,columns='gruppo area tipo rango chiave contributo in_portafoglio taglio negoziati'.split()).to_csv(W/'rango.csv',index=False)
print(len(out),len(U))

