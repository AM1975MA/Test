"""Diagnostica sul catalogo P. Sostituzioni in sequenza, replicando le due estremità."""
from pathlib import Path
src=Path('eq15/replay.py').read_text().split("  if tag in ('F','K'):")[0].replace("for name in ['L','P']:","for name in ['P']:").replace("a=np.load(B/'olc.npz')","a=np.load('esecuzione/C/olc.npz')")
src+="""
  from scipy.special import softmax
  from types import SimpleNamespace
  def part(f,a,b):
   code=Path(f).read_text();return code[code.index(a):code.index(b)]
  env=dict(np=np,pd=pd,softmax=softmax,BASE=.055)
  exec(part('et12/code/stima08.py','PRE=[','def features')+part('et12/code/stima08.py','def predict(','def build(')+part('et182/prices.py','def brake(','def check('),env)
  par=pd.read_csv('eq15/D2_parametri.csv',parse_dates=['month'],float_precision='round_trip').query("model=='pre'").set_index(['month','feature'])
  qo=dict(np.load('tmp/prices_TR.npz'));qc=dict(np.load(T/'prices_TR.npz'));dist0=qo['dist'];testq=qo.copy()
  env['model']=SimpleNamespace(PRE=env['PRE'],CLASSES=env['CLASSES'],BEGIN=days[0],predict=env['predict'])
  env['brake'](testq,pd.concat([par.loc['2026-10-01']]*83,keys=pd.date_range('2020-01-01',periods=83,freq='MS')))
  dc=np.load(T/'C/dist_TR.npy');vk=dict(np.load(T/'fissoK.npz'))
  vc=dict(np.load(T/'C.npz'));oldv={k:v.copy() for k,v in V.items()}
  ds=(np.sort(V['ids'][90,1])!=np.sort(vc['ids'][90,1])).any(-1)
  diff=np.flatnonzero(ds&~np.r_[False,ds[:-1]]);finish=np.flatnonzero(ds&~np.r_[ds[1:],False])
  print(days[diff],days[finish])
  data=[]
  for step,disti in [('H',dist0),('F24',vk['dist']),('F26',testq['dist']),('griglia',dist0),('stop',dc),('avvisi',dc),('pesi',dc),('C',dc)]:
   if step=='griglia':
    for k in ['C','gap','ud1','uneg','recovery','cooldown_rule']:q[k]=np.ascontiguousarray(qc[k])
    original=br.Broker(q,q['bm'].item());confirm=original._buffers[2];confirm[:,cols]=np.where(np.isfinite(confirm[:,cols]),close,np.nan)
   q['dist']=disti
   if step=='avvisi':V['alert'][90,1]=np.where(ds,0,vc['alert'][90,1])
   if step=='pesi':
    for k in ['w','mode','ids']:V[k][90,1,~ds]=vc[k][90,1,~ds]
   if step=='C':V=vc
   for shift in [0,48]:
    row,nav,f,ac=test(1,90,0,m[shift],n-1,'part')
    if step in ('H','C'):
     ref=np.load(T/('eq15_'+('S' if step=='H' else 'C')+'P'+str(shift)+'.npy'),mmap_mode='r')
     np.testing.assert_array_equal(nav[m[shift:]],ref[90,1,0])
    data.append([days[m[shift]].year,step,row['cagr'],row['dd'],row['finale']])
  for what in ['settembre','luglio','entrambi','solo_nomi']:
   V={key:val.copy() for key,val in vc.items()}
   mask=ds.copy()
   if what=='settembre':mask[diff[1]:]=False
   if what=='luglio':mask[:diff[1]]=False
   if what=='solo_nomi':
    for k in np.flatnonzero(mask):
     orig=oldv['ids'][90,1,k];cur=V['ids'][90,1,k]
     ii=np.flatnonzero(~np.isin(cur,orig));val=np.setdiff1d(orig,cur);assert len(ii)==len(val)==1
     if V['alert'][90,1,k]==cur[ii[0]]+1:V['alert'][90,1,k]=val[0]+1
     cur[ii[0]]=val[0]
   else:
    for key in V:
     if key!='ix':V[key][90,1,mask]=oldv[key][90,1,mask]
   for shift in [0,48]:
    row,nav,f,ac=test(1,90,0,m[shift],n-1,'part')
    data.append([days[m[shift]].year,what,row['cagr'],row['dd'],row['finale']])
  export(pd.DataFrame(data,columns='origine passo cagr dd finale'.split()),'ponte')
"""
exec(src)
run('S')
