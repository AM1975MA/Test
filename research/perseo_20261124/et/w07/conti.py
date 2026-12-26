"""Applica le strategie originali ai piani U109 rigenerati. D2 già preparato da W06/storia.sh."""
import os,sys,inspect
from pathlib import Path
out=Path('W07').resolve()
os.chdir('D2');sys.path.insert(0,str(Path('et188').resolve()))
from conti import *
import model,select182
from broker import _Fill
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
# Codice sorgente ET182 invariato nel calcolo. Solo catalogo completo e due rami richiesti.
src=inspect.getsource(select182.dense)
src=src.replace("p=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip').query('market==@m')","p=custom.copy()")
src=src.replace("layers=BRANCH[:1] if ctrl else BRANCH","layers=['D','NO_CLUSTER']")
src=src.replace("np.savez_compressed(W/f'plans_{m}_{typ}.npz',ix=ix,plan=pack[typ],mode=modes[typ])","result[m,typ]=(pack[typ],modes[typ])")
src=src.replace("if e%20==1:print(m,e,nd,flush=True)","pass")
result={};env=dict(select182.__dict__,result=result)
exec(src,env)
p0=pd.read_csv('et12/dati/piani.csv',float_precision='round_trip')
summ=[];zeros=[];grid=[];paths={};fills={};logs=[]
for case in ['archivio','csv','stabile','piena']:
 for m in ['TR','USA','EU']:
  z=market(m);p=p0.query('market==@m').copy()
  p=p[p.date<'2026-11-02'].copy();key=p.origin_a.notna()
  if case!='archivio':
   f=out/f'{m}_{case}_piani.csv'
   if not f.exists():raise FileNotFoundError(f)
   s=pd.read_csv(f)
   assert np.array_equal(s.date,p.loc[key,'date']) and np.array_equal(s.known_nuovo,p.loc[key,'known'])
   assert np.array_equal(s[['a','b']],p.loc[key,['origin_a','origin_b']])
   for i,r in zip(p.index[key],s.itertuples()):
    pair=[r.a_nuovo,r.b_nuovo]
    if p.at[i,'changed']:
     assert r.coppia
     sub=dict(zip([r.a,r.b],p.loc[i,['a','b']]))
     p.loc[i,['a','b']]=[sub[x] for x in pair]
    else:p.loc[i,['a','b']]=pair
    p.loc[i,['origin_a','origin_b']]=pair
  env['custom']=p
  if case=='archivio' or not s.ordine.all():
   env['dense'](m,True)
  else:
   for typ in ['D','NO_CLUSTER']:result[m,typ]=zeros0[m,typ]
  for typ in ['D','NO_CLUSTER']:
   a,b=result[m,typ];x,y=model.choices(m,typ)
   e=((a[0,:,:2]!=x[0,:,:2]).any(1));rev=((a[0,:,:2]!=x[0,:,1::-1]).any(1))
   grid.append([case,m,typ,int(e.sum()),int((e&rev).sum()),int((a[0,:,4]!=x[0,:,4]).sum()),int((b[0]!=y[0]).sum())])
   if case=='archivio':
    np.testing.assert_allclose(a[0],x[0],equal_nan=True,atol=1.e-10)
    np.testing.assert_array_equal(b[0],y[0])
   logs.append(pd.DataFrame(dict(area=m,versione=case,ramo=typ,data=p.date,primo=z.q['tickers'][a[0,:,0].astype(int)],secondo=z.q['tickers'][a[0,:,1].astype(int)],quota=a[0,:,3],riserva=a[0,:,4])))
 if case=='archivio':zeros0=result.copy()
 original=model.choices
 model.choices=lambda m,typ:result[m,typ]
 try:
  pred=model.train(('NO_CLUSTER',0))
  np.save(out/(case+'_S11.npy'),pred)
  for m in ['TR','USA','EU']:
   z=market(m);n=z.n;old=np.load('../tmp190/conti_'+m+'.npz')
   buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
   plan=np.isin(np.arange(n),z.ix).astype('u1')
   for k in ['UNICA','E0013','E0414','S11']:
    rec=recipes[k];t=model.path(m,0,rec.typ)
    ids,w=apply(t,pred,rec,output=True)
    b=list(old['labels']).index(k)
    for sc in [0,1,2,3]:
     y,nav,ac,f=compute(z,t,k,0,ids,w,sc,np.zeros(n,np.int32),plan,buf,arr)
     chk=check(z,k,0,sc,f,nav,None)
     ref=old['nav'][-1,b,sc];err=np.max(abs(nav-ref))
     if case=='archivio':assert err<1.e-7,(m,k,err)
     label='_'.join([m,case,k,SC[sc]])
     paths[label]=nav.copy();fills[label]=f.copy()
     for j,count in [(0,82),(z.start,58),(z.months[24],34)]:
      years=(z.days[-1]-z.days[j]).days/365.2425
      def stat(v):
       a=v[j:];return 100*((a[-1]/a[0])**(1/years)-1),100*(1-a/np.maximum.accumulate(a)).max()
      c,d=stat(nav);co,do=stat(ref)
      summ.append([m,case,k,SC[sc],count,c,d,c-co,d-do,nav[j],nav[-1],len(f[f['day']>=j]),f['fee'][f['day']>=j].sum(),err,chk[1]])
   paths[m+'_date']=z.days.to_numpy()
 finally:model.choices=original
 tab=pd.DataFrame(summ,columns='area versione modello scenario mesi CAGR DD delta_CAGR delta_DD iniziale finale ordini costi max_scarto_NAV errore_contabile'.split())
 tab.to_csv(out/'risultati.csv',index=False)
 pd.DataFrame(grid,columns='versione area ramo ordine_diverso coppia_diversa riserva_diversa giorni_modo_diverso'.split()).to_csv(out/'differenze.csv',index=False)
 print(tab.query("versione==@case and scenario=='base' and mesi==34")[['area','modello','CAGR','DD','delta_CAGR','delta_DD']].to_string(index=False),flush=True)
pd.concat(logs).to_csv(out/'formazioni.csv.gz',index=False)
np.savez_compressed(out/'nav.npz',**paths);np.savez_compressed(out/'ordini.npz',**fills)
