"""Verifica della selezione agli istanti Ridge, contabilità per strumento, volumi. Nessun input torna nei segnali."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from scipy.stats import rankdata
sys.path.insert(0,str(Path('W10').absolute()))
import conto
p=Path('W25/privato');r=Path('W25/riepiloghi')
df=pd.read_csv('W17/privato/universo.csv',keep_default_na=False)
groups=['FULL']+[f'{n:02}{k}' for n in range(1,16) for k in 'AB']
def write(rows,cols,name):
 a=pd.DataFrame(rows,columns=cols.split())
 a.to_csv(p/(name+'.csv.gz'),index=False,float_format='%.13g',compression={'method':'gzip','mtime':0})
 print(name,len(a),flush=True)
def pnl(v,f):
 # Portafoglio dopo gli ordini. La differenza fra prezzo di stop e open è inclusa nel risultato lordo del titolo.
 i=f['day'].astype(int)-start;j=f['id'].astype(int)
 u,ix=np.unique(j,return_inverse=True)
 ht=np.zeros((len(v)-1,len(u)));fee=np.zeros_like(ht);stop=np.zeros_like(ht)
 np.add.at(ht,(i,ix),f['qty']);np.add.at(fee,(i,ix),f['fee'])
 np.add.at(stop,(i,ix),f['qty']*(op[i+start,j]-f['price']))
 ht=ht.cumsum(0);assert (ht>=0).all()
 move=op[start+1:end+1,u]-op[start:end,u]
 if div is not None:move+=div[start+1:end+1,u]
 gross=ht*move+stop
 assert np.isfinite(gross).all()
 err=np.max(abs((gross-fee).sum(1)-np.diff(v)))
 assert err<1e-6
 delta=np.diff(v)
 fac=100*np.divide(np.log1p(delta/v[:-1]),delta,out=1/v[:-1],where=delta!=0)
 def month(a):return np.add.reduceat(a*fac[:,None],mo[:-1],axis=0)
 A=month(gross);F=month(-fee);S=month(stop)
 np.testing.assert_allclose((A+F).sum(1),100*np.diff(np.log(v[mo])),atol=1.e-9)
 t,h=np.nonzero((abs(A)+abs(F))>1.e-14)
 part.extend(zip([g]*len(t),[m]*len(t),[sc]*len(t),[key]*len(t),months[t],names[u[h]],A[t,h],F[t,h],S[t,h],(A+F)[t,h]))
 return err
part=[];order=[];score=[];counts=[];stats=[];monthly=[];maxerr=0.
for m in ['TR','USA','EU']:
 cat=df[df.market==m].reset_index(drop=True);names=cat.ticker.values
 q=conto.carica(m);d=pd.DatetimeIndex(q['dates'])
 assert np.array_equal(q['tickers'][:-2],names)
 op,lo,pc,obs,_,med,div=conto.griglia(m,m=='TR')
 with np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as c:
  off=pd.DatetimeIndex(c['dates']).get_loc(d[0]);l=np.log(c['close'])
  adj=c['open'][off:off+len(d)];vol=c['volume'][off:off+len(d)]
  assert np.array_equal(c['names'],names)
 if m=='TR':
  with np.load('conto_TR/barre.npz') as z:
   oo,ll,hi,cc,vol,dd,ss,seen=np.moveaxis(z['raw'],2,0)
   valid=(seen==1)&(vol>0)&(ll>0)&(hi>=ll)&(cc>0)&(oo>0)&(oo<=hi+1e-6)&(oo>=ll-1e-6)
 for g in groups:
  keep=cat[g].values if g!='FULL' else np.load('W19/privato/universi.npz')['FULL_'+m+'_B']
  with np.load(p/f'conti_{g}_{m}.npz') as a:
   start=int(a['start']);end=len(d)-1;mo=a['mo'];months=d[start+mo[:-1]].strftime('%Y-%m').to_numpy()
   for tag in [n[:-4] for n in a.files if n.endswith('_ord')]:
    key,sc=tag.split('_');v=a[tag];f=a[tag+'_ord']
    monthly.extend(zip([g]*34,[m]*34,[sc]*34,[key]*34,months,v[mo[:-1]],v[mo[1:]],np.diff(np.log(v[mo]))))
    if key not in ('D','XB','R'):continue
    i,j=f['day'].astype(int),f['id'].astype(int)
    if sc in ('base','ritardo'):
     maxerr=max(maxerr,pnl(v,f))
    for label,b,e in [('tutto',0,34),('prima',0,24),('2024',0,12),('2025',12,24),('2026',24,34)]:
     y=v[mo[b]:mo[e]+1];ret=np.diff(y)/y[:-1];sub=f[(i>=start+mo[b])&(i<start+mo[e])]
     stats.append([g,m,sc,key,label,100*(y[-1]/y[0]-1),100*((y/np.maximum.accumulate(y)).min()-1),np.sqrt(252)*ret.mean()/ret.std(ddof=1),len(sub),sub['stop'].sum(),sub['fee'].sum(),abs(sub['price']*sub['qty']).sum(),y[-1]])
    if m=='TR':
     dt=d[i].strftime('%Y-%m-%d').to_numpy();assert (dt>=cat.listing.values[j]).all()
     order.extend(zip([g]*len(f),[sc]*len(f),[key]*len(f),dt,names[j],np.where(f['stop'],'stop',np.where(f['qty']>0,'acquisto','vendita')),f['qty'],f['price'],f['fee'],vol[i,j],med[i,j],valid[i,j]))
   ids={k:a[k+'_ids'] for k in ('R','D','N','XB')}
   assert np.array_equal(ids['D'],ids['XB'])
   active={k:a[k+'_w']>0 for k in ids}
   assert np.array_equal(active['D'],active['XB'])
   for t,(x,y) in enumerate(zip(mo[:-1]+1,np.minimum(mo[1:]+1,mo[-1]))):
    k=x+start;h=k+off
    good=keep&np.isfinite(l[h-1])&(np.isfinite(np.diff(l[h-127:h],axis=0)).sum(0)>=100)
    for lag in (0,1):
     b,e=k+lag,min(y+start+lag,end)
     # Rendimento di controllo solo, apertura rettificata su entrambe le estremità.
     rt=100*(adj[e]/adj[b]-1)
     ok=good&np.isfinite(rt)&(adj[b]>0)&(adj[e]>0)
     rank=np.full(len(good),np.nan);rank[ok]=100*(rankdata(rt[ok])-1)/(ok.sum()-1)
     atm=np.nanmedian(rt[ok]);p90=np.nanpercentile(rt[ok],90)
     sel={key:ids[key][x][active[key][x]] for key in ('R','D','N')}
     ncommon=len(set(sel['R'])&set(sel['D']))
     counts.append([g,m,months[t],lag,good.sum(),ok.sum(),atm,p90,len(sel['R']),len(sel['D']),ncommon,int(set(sel['R'])==set(sel['D']))])
     for key,u in sel.items():
      for j in u:
       score.append([g,m,months[t],lag,key,names[j],str(d[b].date()),str(d[e].date()),int(good[j]),int(ok[j]),rank[j],rt[j],rt[j]-atm])
 print(m,flush=True)
write(part,'g area sc k mese ticker lordo commissioni scarto_stop netto','contributi')
write(order,'g sc k data isin lato quota prezzo costo volume med20 valida','ordiniTR')
write(score,'g area mese lag k ticker inizio fine eleggibile valutabile percentile rendimento sopra_mediana','scelte')
write(counts,'g area mese lag eleggibili valutabili centro p90 nR nD comuni stessa','copertura')
write(stats,'g area sc k periodo rendimento dd sharpe ordini stop costi scambi fine','periodi')
write(monthly,'g area sc k mese apertura chiusura log','mesi')
print('Errore massimo P&L',maxerr)
