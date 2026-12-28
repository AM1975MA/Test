"""Una riga per settore, gruppo e mese. I rendimenti futuri sono solo etichette."""
import numpy as np,pandas as pd,warnings
from pathlib import Path
warnings.filterwarnings('ignore',category=RuntimeWarning)
P=Path('W26/privato');R=Path('W26/riepiloghi')
G=['FULL']+[f'{i:02}{c}' for i in range(1,16) for c in 'AB']
M=['TR','USA','EU']
cat=pd.read_csv('W25/privato/universo.csv',keep_default_na=False)
se=pd.read_csv('W19/privato/settori.csv',keep_default_na=False)
cat=cat.merge(se,on=['market','ticker','indice','gruppo17'],validate='1:1',how='left')
assert cat.settore.notna().all()
cat['tema']=np.select([cat.indice.str.contains('^(?:msci|ftse) korea '),cat.indice.str.contains('gold miners|commodity producers gold')],['Corea','Auriferi'],'')
def load(m):
 c=cat[cat.market==m].reset_index(drop=True)
 with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as u:
  assert np.array_equal(u['names'],c.ticker)
  return c,pd.DatetimeIndex(u['dates']),u['open'],np.log(u['close'])
def write(a,n,folder=R):
 a.to_csv(folder/(n+'.csv'),index=False,float_format='%.12g')
def calc(nominale=False):
 allrows=[]
 for m in M:
  c,d,op,L=load(m)
  sector=c.settore.to_numpy()
  mask=~np.isin(sector,['','metalli_preziosi']) & (c.tema.to_numpy()=='')
  with np.load(P/'KO'/f'FULL_{m}.npz') as a:
   h=a['h'];mo=a['mo'];days=pd.DatetimeIndex(a['dates']);ix=d.get_indexer(days)
   assert ix.min()>126 and (np.diff(ix)==1).all()
  if nominale and m=='TR':
   with np.load('conto_TR/barre.npz') as u:
    oo,lo,hi,cc,vol,dv,split,seen=np.moveaxis(u['raw'],2,0)
    ok=(seen==1)&(vol>0)&(lo>0)&(hi>=lo)&(cc>0)&(oo>=lo-1e-6)&(oo<=hi+1e-6)
    assert np.all((split==1)|~np.isfinite(split))
    cum=np.nan_to_num(dv).cumsum(axis=0)
  # Features a fine mese. Definizione del paniere indipendente dalla validità delle aperture future.
  info=[]
  for t,k in enumerate(h):
   b=ix[k];e=ix[min(h[t+1] if t+1<len(h) else mo[-1],mo[-1])];u=b-2
   assert d[u].month!=d[b].month and d[u+1].month==d[b].month
   l=L[u-126:u+1];r=np.diff(l,axis=0)
   good=mask & np.isfinite(l[-1]) & (np.isfinite(r).sum(0)>=100)
   x=np.column_stack([*(np.expm1(l[-1]-l[-1-i]) for i in [21,63,126]),np.nanstd(r[-21:],axis=0,ddof=1),
                      np.expm1(l[-1]-l[-6]),np.expm1(l[-1]-np.nanmax(l[-63:],axis=0))])*100
   def ret(i,j):return np.where((op[i]>0)&(op[j]>0),100*(op[j]/op[i]-1),np.nan)
   y=ret(b,e);ylag=ret(b+1,min(e+1,ix[-1]))
   if nominale and m=='TR' and t<24:
    j=k;v=ix.searchsorted(e)
    cash=np.where(ok[j]&ok[v],100*((oo[v]+cum[v]-cum[j])/oo[j]-1),np.nan)
    y=np.where(np.isfinite(y),y,cash)
   info.append((good,x,y,ylag,d[u].date(),d[b].date(),d[e].date(),days[mo[23+t]].date()))
  for g in G:
   with np.load(P/'KO'/f'{g}_{m}.npz') as a:
    keep=a['keep'];raw=a['raw'];D=a['D_ids'][h];R0=a['R_ids'][h];N=a['N_ids'][h]
    assert not (keep & c.tema.ne('').to_numpy()).any()
    assert np.array_equal(h,a['h'])
    for vals,k in [(D,'D'),(R0,'R'),(N,'N')]:vals[a[k+'_w'][h]<=0]=len(c)
   def active(ids):
    ar=np.zeros((len(h),len(c)+2),bool)
    js=ids.reshape(len(h),-1)
    ar[np.arange(len(h))[:,None],js]=True
    return ar[:,:len(c)]
   actions=[active(j) for j in [raw[:,9:],raw[:,9],raw[:,12],D,N,R0,raw[:,:9]]]
   rows=[]
   for t,(gd,x,y,yl,date,start,end,cut) in enumerate(info):
    j=np.flatnonzero(gd&keep)
    data=np.column_stack((x[j],y[j],yl[j],*(v[t,j].astype(int) for v in actions)))
    rows.append(pd.DataFrame(data,columns='m21 m63 m126 vol m5 dd y rit H filtro libero D N R ridge'.split()).assign(
      t=t,fam=c.family.values[j],settore=sector[j]))
   a=pd.concat(rows,ignore_index=True)
   k=['t','settore'];mvars=['m21','m63','m126','vol','m5','dd','y','rit'];fvars='H filtro libero D N R ridge'.split()
   f=a.groupby(k+['fam'])[mvars].mean()
   agg=f.groupby(level=k).mean().join(a.groupby(k)[fvars].max()).join(a.groupby(k).y.agg(linee='size',valide='count')).join(f.groupby(level=k).y.agg(famiglie='size',utili='count')).reset_index()
   for i,col in enumerate(['ultima','apertura','fine','taglio'],4):agg[col]=agg.t.map({j:row[i] for j,row in enumerate(info)})
   agg['mese']=agg.apertura.astype(str).str[:7]
   agg['g']=g;agg['area']=m
   assert agg.t.nunique()==58
   allrows.append(agg)
  print(m,flush=True)
 a=pd.concat(allrows,ignore_index=True)
 assert not a.duplicated(['area','g','t','settore']).any()
 print(a[['m21','m63','m126','vol','m5','dd','y','rit']].isna().sum())
 # Una misura di prezzo assente vale la media di training nella regressione standardizzata.
 a.to_csv(P/('settori_alt.csv.gz' if nominale else 'settori.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
if __name__=='__main__':calc()
