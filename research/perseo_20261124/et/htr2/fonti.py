"""HTR2A. Origini TR. Eseguire con HTR1 disponibile, archivi W08 e W07 originali."""
from pathlib import Path
import numpy as np,pandas as pd,zipfile,hashlib
H=Path('../ht');V=Path('../verify/ETF');P=Path('privati');out=Path('out')
def leggi(arch,n):
 with zipfile.ZipFile(V/f'Perseo_{arch}.zip') as z:
  return pd.read_csv(z.open(n),compression='gzip' if n.endswith('gz') else None)
R=H/'origin/W09'
for l in (R/'fonti.sha256').read_text().splitlines():
 sha,name=l.split(maxsplit=1)
 if name.endswith(('W07.zip','W08.zip')):assert hashlib.sha256((V/Path(name).name).read_bytes()).hexdigest()==sha
m=leggi('W07','W07/TR_mom.csv')
s=leggi('W08','W08/u75/segnali.csv.gz').query("market=='TR' and bps==15").reset_index(drop=True)
t=leggi('W08','W08/stati/tail/coppie_TR15.csv')
fit=leggi('W08','W08/stati/tail/fit_TR15.csv')
assert (fit.last_maturity<fit.cutoff).all()
def eq(x,y,cols):
 return (x[cols].fillna('-').reset_index(drop=True)==y[cols].fillna('-').reset_index(drop=True)).all(axis=1)
assert eq(s,m,['known','date','a','b']).all() 
invert=~eq(s,t,['date','a','b'])
assert eq(s,t.rename(columns={'a':'b','b':'a'}),['date','a','b'])[invert].all()
assert (t.loc[invert,['w1','w2']].values==.5).all()
assert (s.known<s.date).all() and (s.local_known<s.date).all()
with np.load(H/'base109/TR.npz') as z:
 names=z['names'];days=pd.DatetimeIndex(z['dates']);op=z['open'].astype(float);cl=z['close'].astype(float);vol=z['volume']
with zipfile.ZipFile(next(V.parent.glob('OLC108*.zip'))) as arc:
 meta=pd.read_csv(arc.open('OLC108/data/UNIVERSE_COVERAGE.csv'))
st=meta.set_index('isin').reindex(names).retrieved_utc
assert st.notna().all()
clock=pd.to_datetime(st,utc=True,format='mixed').dt.date
rows=[]
for i,x in s.iterrows():
 cut=days.searchsorted(x.date)
 a,b=x.a,x.b;real=np.nan;last=None;n=0;d=np.nan;before=0
 if pd.notna(a) and pd.notna(b):
  j=[np.where(names==v)[0].item() for v in (a,b)]
  u=op[cut-63:cut,j];c=cl[cut-63:cut,j];v=cl[cut-64:cut-1,j]
  v0=np.clip(np.log(u/v),-.1,.1)+np.clip(np.log(c/u),-.1,.1)
  valid=np.isfinite(v0).all(1);n=int(valid.sum())
  before=sum(clock.loc[q]<pd.Timestamp(x.date).date() for q in (a,b))
  if n:
   last=str(days[cut-63:cut][valid][-1].date());d=np.diff(v0[valid].sum(0))[0]
  if n>=50 and abs(d)>1e-12:real=float(d<0);assert last<=x.known
 if invert[i]:
  assert np.isfinite(real)
  cols=[np.where(names==v)[0].item() for v in (t.a[i],t.b[i])]
  r=op[cut-63:cut,cols];cc=cl[cut-63:cut,cols];pp=cl[cut-64:cut-1,cols]
  rev=np.clip(np.log(r/pp),-.1,.1)+np.clip(np.log(cc/r),-.1,.1)
  v1=rev[np.isfinite(rev).all(1)].sum(0)
  assert (x.a if real else x.b)==(t.a[i] if v1[0]>v1[1] else t.b[i])
 rows.append(dict(inversione=invert[i],data=x.date,known=x.known,local=x.local_known,a=a,b=b,osservazioni=n,ultimo=last,punteggio_b_meno_a=d,prima_prevale=real,riscontro=m.MOMENTO.iloc[i],copie_antecedenti=before,formazione=x.date<'2026-11-02',fine_training=x.latest_training_end))
q=pd.DataFrame(rows);q.to_csv(P/'U75_U90.csv',index=False)
np.testing.assert_equal(q.prima_prevale.values,m.MOMENTO.values)
# Raccordo col libro TR conservato in U90 e W09 includendo anche la coda.
src=H/'origin/inputs/Perseo_F29/frozen/project'
o=pd.read_csv(src/'u90/risultati/ORDINI_TR.csv.gz')
ds=[]
for j in ['MOMENTUM_2020','U75']:
 a=pd.read_csv(R/('TR_'+j+'.csv'));b=o.query("method==@j and bps==15 and lag==0")
 keys=['date','ticker','kind'];a,b=[y.set_index(keys).sort_index() for y in [a,b]]
 assert a.index.equals(b.index)
 i=a.index.get_level_values('date');v=(a[['price','fee','signed_notional']]-b[['price','fee','signed_notional']]).abs().max(1)
 for z,sel in [('prima',i<'2026-11-02'),('terminale',i=='2026-11-02'),('dopo',i>'2026-11-02')]:
  ds.append(dict(libro=j,periodo=z,righe=sel.sum(),diverse=(v[sel]>1.e-7).sum(),max_scarto=v[sel].max()))
pd.DataFrame(ds).to_csv(out/'raccordo.csv',index=False)
# Prezzi del conto, mediana nota e disponibilità. Il primo tratto non permette la replica completa senza preistoria.
with np.load(H/'work/conto_TR/barre.npz') as z: raw=z['raw'];pc=z['pc'];med=z['med']
with np.load(H/'work/conto_TR/assi.npz') as z: dates=pd.DatetimeIndex(z['dates']); np.testing.assert_equal(z['names'],names)
o,l,h,c,v,div,sp,obs=np.moveaxis(raw,2,0)
valid=(obs==1)&(v>0)&(l>0)&(h>=l)&(c>0)&(o>0)&(o<=h+1e-6)&(o>=l-1e-6)
last=pd.DataFrame(np.where(valid,c,np.nan)).ffill().shift().to_numpy()
me=pd.DataFrame(np.where(valid,v,0.)).rolling(20).median().shift().to_numpy()
z=pd.read_csv(H/'privati/Z_1_10.csv');k=z.k.values;j=z.j.values;f=z.eseguite>0
qf=q[q.formazione];u=qf.fine_training.notna()
a=dict(inversioni=invert.sum(),prima_inversione=s.date[invert].min(),vincitori_diversi=0,eventi=len(qf),coppie=qf.a.notna().sum(),dati_validi=qf.prima_prevale.notna().sum(),attivi_inclusa_data_finale=q.prima_prevale.notna().sum(),direzioni_diverse=0,stima_presente=u.sum(),fine_anteriore=(qf.fine_training[u]<qf.data[u]).sum(),fit_generatore=len(fit),fit_maturi=(fit.last_maturity<fit.cutoff).sum(),copie_OLC108_prima=qf.copie_antecedenti.sum(),coppie_per_due=2*qf.a.notna().sum(),mediane_ricostruite=np.isfinite(me[20:]).sum(),mediane_diverse=(~np.isclose(me[20:],med[20:],equal_nan=True)).sum(),richieste=len(z),ordini=f.sum(),prezzi_ricostruiti=np.isfinite(last[k,j]).sum(),divergenza_pc=(~np.isclose(pc[k,j],last[k,j],atol=1e-8,rtol=0,equal_nan=True)).sum(),divergenza_med=(~np.isclose(med[k,j],me[k,j],equal_nan=True)).sum(),data_prima=dates[k.min()].date())
prev=np.roll(valid,1,axis=0)[k,j];g=np.where(valid,np.arange(len(valid))[:,None],-1)
ago=np.maximum.accumulate(g,axis=0)[k-1,j]
z=z.assign(usa_ultima=prev,ritardo_chiusura=np.where(ago>=0,k-ago,np.nan),pc_nativo=pc[k,j],pc_ricalcolo=last[k,j])
z.to_csv(P/'cronologia_conto.csv',index=False)
a.update(chiusura_non_precedente=(~prev&f).sum(),max_eta=z.ritardo_chiusura[f].max(),ultimi_ingressi=clock.max())
pd.DataFrame([a]).to_csv(out/'fonti.csv',index=False)
print(a); print(ds)
