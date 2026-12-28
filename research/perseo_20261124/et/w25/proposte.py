"""Origine dei voti e verifica di coerenza delle aperture. Solo dopo gli ordini."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W24'))
from conti24 import *
p=root/'W25/privato';r=root/'W25/riepiloghi'
cat=pd.read_csv(p/'universo.csv',keep_default_na=False).query("market=='TR'").reset_index(drop=True)
k=cat.indice.str.contains('^(?:msci|ftse) korea ');o=cat.indice.str.contains('gold miners|commodity producers gold')
cat['tema']=np.select([k,o],['Corea','Auriferi'],'Altre')
C.raw={m:C.pre(m) for m in M}
rows=[]
for g in groups:
 with np.load(p/f'dist_{g}.npz') as ar:assign(ar)
 pp={}
 for m in M:
  with np.load(p/f'plan_{g}_{m}.npz') as ar:pp[m]={k:ar[k] for k in ar}
 model.choices=lambda m,typ:(pp[m][typ],pp[m][typ+'_mode'])
 pred=model.train(('NO_CLUSTER',0))
 m='TR';z=model.market(m);lib=C.getlib(m,pp[m],pred);raw=A.assembly(m,z,pp[m]);w=A.vote(raw)['D']
 v=A.finalvote(lib,w,z.cash,C.ensemble(lib,z.cash)[2:])
 with np.load(p/f'conti_{g}_TR.npz') as a:
  i=int(a['start']);end=z.n-1
  np.testing.assert_array_equal(v[0][i:end],a['D_ids']);np.testing.assert_allclose(v[1][i:end],a['D_w'],atol=1.e-12)
  for t in a['mo'][:-1]+1:
   h=t+i
   for j,wt in zip(a['D_ids'][t],a['D_w'][t]):
    if wt<=0:continue
    scores=(((lib[0][:,h]==j)*lib[1][:,h]).sum(1)*w[h])
    assert scores.sum()>0
    a1=scores[:9].sum();a2=scores[9:].sum()
    src='storici' if a1==0 else 'Ridge' if a2==0 else 'entrambi'
    rows.append([g,z.days[h].strftime('%Y-%m'),cat.ticker[j],cat.symbol[j],cat.tema[j],src,a1,a2,wt])
b=pd.DataFrame(rows,columns='g mese isin simbolo tema fonte voto_ridge voto_storico peso'.split());b.to_csv(p/'proposte.csv',index=False)
b=b[b.g!='FULL']
ans=b.groupby(['mese','tema','fonte']).agg(posizioni=('isin','size'),panieri=('g','nunique'),peso_medio=('peso','mean')).reset_index()
ans.to_csv(r/'proposte.csv',index=False,float_format='%.10g')
print(ans.query("mese in ('2026-02','2026-04','2026-05','2026-08')").round(2).to_string(index=False))
# Nessuna quotazione futura inserita nel conto. Controllo storico, due serie correlate.
with np.load(root/'conto_TR/barre.npz') as a:op,lo,hi,cc,vol,dv,sp,obs=np.moveaxis(a['raw'],2,0)
d=pd.DatetimeIndex(conto.carica('TR')['dates'])
with np.load(root/'D2/inputs/Perseo_F29/frozen/corrette/TR.npz') as a:
 ix=pd.DatetimeIndex(a['dates']).get_indexer(d);assert ix.min()>=0
 adj=a['open'][ix]
 assert np.array_equal(a['names'],cat.ticker.values)
sel=(d[1:]>='2024-01-03')&(d[1:]<='2026-11-02')
cc=[]
for j in np.flatnonzero(k|o|cat.symbol.isin(['HYCN.DE','HDR0.DE','VVSM.DE'])):
 valid=(obs[:,j]==1)&(op[:,j]>0)&(vol[:,j]>0)&(lo[:,j]<=op[:,j]+1e-6)&(hi[:,j]>=op[:,j]-1e-6)&(adj[:,j]>0)
 mask=sel&valid[1:]&valid[:-1]
 nominal=(op[1:,j]+np.nan_to_num(dv[1:,j]))/op[:-1,j]-1
 rect=adj[1:,j]/adj[:-1,j]-1
 delta=abs(nominal-rect)[mask]*10000
 cc.append([cat.symbol[j],cat.tema[j],sel.sum(),mask.sum(),np.median(delta),np.max(delta),(delta>10).sum(),np.max(np.abs(nominal[mask]))*100])
t=pd.DataFrame(cc,columns='symbol tema intervalli validi mediana_pb massimo_pb oltre10_pb movimento_max_abs_pct'.split())
t.to_csv(p/'aperture.csv',index=False)
print(t.round(3).to_string(index=False))
