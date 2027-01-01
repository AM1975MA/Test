from pathlib import Path
import pandas as pd,numpy as np,zipfile
src=Path('conto.py').read_text()
exec(src[:src.index('def run(')])
tr=pd.read_csv('privati/incroci.csv').query("modello=='Z' and ritardo==1 and limite==10")
bad=tr[~tr.fonte_concorde]
res=[]
ds=pd.read_csv('controlli/D2_conto.csv').set_index(['symbol','day'])
for row in bad.itertuples():
 ref=ds.loc[(row.simbolo,row.data),['o','l','h','c','v']].values.astype(float)
 ft=pd.read_csv('cache/ft/'+row.simbolo[:-3]+'_full.csv.gz').set_index('date').loc[row.data,['o','l','h','c','v']].values
 got=raw[row.k,row.j,:5]
 np.testing.assert_allclose(ref,got,atol=1.e-6,rtol=1.e-7)
 assert ref[-1]==ft[-1] and np.max(np.abs(ref[:4]-ft[:4]))<=.0052
 res.append(dict(data=row.data,simbolo=row.simbolo,euro=row.euro,scarto_prezzi_max=abs(ref[:4]-ft[:4]).max(),volume=ft[-1],data_dopo=ds.loc[(row.simbolo,row.data),'dopo']))
pd.DataFrame(res).to_csv('privati/integrazioni.csv',index=False)
print('D2',len(res),sum(x['euro'] for x in res),max(x['scarto_prezzi_max'] for x in res),set(x['data_dopo'] for x in res))
# Soltanto divieto di esecuzione. Resta invariato ogni prezzo di valorizzazione e di riferimento.
def replay(idx):
 ar=[v.copy() if i==3 else v for i,v in enumerate(a)]
 ar[3][idx]=0
 w=[np.ascontiguousarray(t,'i' if i==0 else float) for i,t in enumerate([p['Zj'],p['Zw'],b['FULL_mode'],dist,b['FULL_cap'],b['FULL_shock'],p['Zq']])]
 y=np.zeros(n);od=np.zeros((n*16,6));cnt=np.zeros(1+64*n*10)
 t=f(n,N,bm,1,.10,.0015,.001,.01,*[i.ctypes.data for i in ar+w+[y,od,cnt]])
 assert (y>0).all() and t>0
 first=np.flatnonzero(abs(y-refnav)>1.e-7)
 return dict(eseguiti=t,finale=y[-1],variazione=y[-1]-refnav[-1],prima_data=dates[first[0]].date() if len(first) else None)
refnav=load('g7priv/TR_FULL_libro.npz')['c1Z']
u=replay((bad.k.values,bad.j.values));print('5 righe',u)
# L'eventuale nuovo percorso potrebbe incontrare altri strumenti nelle stesse sedute.
mask=(raw[:,:,4]>0)&~(R['volume'][index]>0)
v=replay(mask);print('tutte le barre senza volume in F29',mask.sum(),v)
pd.DataFrame([dict(prova='cinque',**u),dict(prova='tutte_senza_volume_F29',**v)]).to_csv('risultati/integrazioni.csv',index=False)
# Prova di smobilizzo aggiuntiva dalla data terminale effettiva. Le quote sono quelle prima dell'apertura.
q=pd.read_csv('risultati/conti.csv').query("modello=='Z' and ritardo==1 and limite==10").iloc[0]
cash=q.cassa_finale;rights=q.diritti_finali
lots=np.zeros(N,int)
np.add.at(lots,tr.j,np.where(tr.tipo==1,1,-1)*tr.eseguite)
assert np.all(lots>=0) and abs(lots@e['op'][-1]-q.quote_finali)<1e-5
ids=np.flatnonzero(lots);marks=e['op'][-1].copy()
s=tr[tr.tipo.eq(3)&(tr.k==n-2)];urgent=set(s.loc[s.eseguite<s.richieste,'j'])
with zipfile.ZipFile(next(Path('../verify').glob('OLC108*.zip'))) as arc:
 bars={j:pd.read_csv(arc.open('OLC108/data/prices/'+cat.symbol.iloc[j]+'.csv.gz'),compression='gzip',parse_dates=['date']).set_index('date') for j in ids}
shared=pd.DatetimeIndex(R['dates']);ds=shared[shared>=dates[-1]]
assert ds[0]==dates[-1] and len(ds)>=5
hist={j:list(e['vol'][-21:-1,j]) for j in ids}
logs=[];agg=[]
for nday,day in enumerate(ds,1):
 for j in ids:
  line=bars[j].loc[day]
  assert line.split_ratio==1 and line.observed and line.open>0 and line.high>=line.open>=line.low>0 and line.volume>0
  if nday==1:
   assert line.open==e['op'][-1,j] and line.volume==e['vol'][-1,j]
   assert np.median(hist[j])==e['med'][-1,j]
  else:rights+=lots[j]*line.dividend
  marks[j]=line.open
  before=lots[j];med=np.median(hist[j][-20:]);hist[j].append(line.volume)
  sold=min(int(np.floor(.1*min(med,line.volume))),before)
  price=line.open*(.999 if j in urgent else 1)
  if sold:cash+=sold*price*.9985-1
  lots[j]-=sold
  logs.append(dict(data=day.date(),simbolo=cat.symbol.iloc[j],inizio=before,volume=line.volume,mediana=med,urgente=j in urgent,vendute=sold,fine=lots[j],valore=lots[j]*line.open))
 rest=lots@marks
 agg.append(dict(aperture=nday,data=day.date(),cassa=cash,diritti=rights,residuo=rest,totale=cash+rights+rest,residuo_pct=100*rest/(cash+rights+rest)))
pd.DataFrame(logs).to_csv('privati/smobilizzo.csv',index=False)
pd.DataFrame(agg).to_csv('risultati/smobilizzo.csv',index=False)
print(pd.DataFrame(agg).round(2).to_string(index=False))
