"""Lettura successiva. Distingue la lista ORIG dalle coppie e dai mesi che determinano il saldo."""
from analisi import *
a=np.load('tmp195/coppie_TR_0.npz');h=np.load(T/'coppie_TR_0.npz');z=np.load(T/'adattivo_TR.npz');f=pd.read_csv('tmp/families_TR.csv').family.to_numpy()
days=pd.DatetimeIndex(np.load('tmp/prices_TR.npz')['dates'])
dates=days[h['ix'][-43:]];m=pd.DatetimeIndex(z['dates']).searchsorted(dates,side='right')-1
mask=z['mask'][1,m]
rows=[]
for k in ['D','N']:
 orig=a[k][90,-43:,:2].astype(int);alt=h[k][90,-43:,:2].astype(int)
 np.testing.assert_array_equal(a[k][90],h[k][-1])
 match=(np.sort(f[orig])==np.sort(f[alt])).all(1)
 passed=np.take_along_axis(mask,orig,1)
 for i,d in enumerate(dates):
  rows.append([k,d.date(),int((~passed[i]).sum()),int(match[i]),int(len(set(f[orig[i]])-set(f[alt[i]])))])
export('coppie',rows,'selezione data esclusi stesseFamiglie famiglieCambiate')
data=pd.read_csv(O/'mesi.csv');rows=[]
for b in mod:
 p=data.query('modello==@b')
 x=p.deltaRelativoHL
 rows.append([b,p.loc[x.idxmin(),'mese'],x.min(),(x>0).sum(),np.prod(x+1)-1,np.prod(x.drop(x.idxmin())+1)-1,np.prod(np.sort(x+1)[3:])-1])
export('dipendenza',rows,'modello peggiore relativoPeggiore mesiPositivi totale senzaPeggiore senzaTrePeggiori')
data=pd.read_csv(T/'segnale_mesi.csv');rows=[]
for area in ['TR','EU','USA']:
 p=data.query('area==@area')
 base=p[p.filtro=='A'].set_index('data');q=p[p.filtro=='H'].set_index('data')
 use=(base.primi10_validi==10)&(q.primi10_validi==10)
 rows.append([area,use.sum(),base[use].extra10.mean(),q[use].extra10.mean(),base[use].r10.mean(),q[use].r10.mean(),(q.extra10>base.extra10+1.e-10).sum(),(q.extra10<base.extra10-1.e-10).sum()])
export('completi',rows,'area mesiCompleti extraA extraH lordoA lordoH mesiMigliori mesiPeggiori')
