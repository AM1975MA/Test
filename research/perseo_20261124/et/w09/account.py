from pathlib import Path
import numpy as np,pandas as pd,sys,os,ctypes as ct,subprocess
B=Path('W09').resolve();R=Path('rebuild').resolve()
os.chdir('D2')
sys.path.insert(0,str(Path('et188').resolve()))
import conti as co,model,broker
from broker import _Fill
from functools import lru_cache
ref=np.load('../W08/nav.npz');old=np.load('../W08/ordini.npz')
def readq(m,tag):
 f=np.load(R/('grid_'+m+tag+'.npz'))
 q={k:np.ascontiguousarray(f[k]) for k in f.files if k not in ('calendar','close','UH','SA','sig')}
 q['risk_mode']=q['risk_mode'].astype(np.uint8)
 return q
model.loadq=lambda m:readq(m,'d2')
@lru_cache(None)
def new(m,typ):
 f=np.load(R/f'plans_{m}_{typ}.npz')
 return f['plan'],f['mode']
model.choices=new
pred=model.train(('NO_CLUSTER',0))
np.testing.assert_allclose(pred,np.load('../W07/archivio_S11.npy'),atol=1.e-10,rtol=0,equal_nan=True)
d=pred[:,:12].copy();aud=[]
for mon in pd.period_range('2024-01','2026-10',freq='3M'):
 k=mon.ordinal;use=(d[:,9]>=k)&(d[:,9]<k+3)
 part=d.copy();part[part[:,10]>=k,6:9]=np.nan
 part[part[:,9]>=k+3,:9]=np.nan
 y=model.from_pairs(part)
 np.testing.assert_allclose(y[use,12:],pred[use,12:],atol=1.e-12,rtol=0,equal_nan=True)
 tr=d[np.isfinite(d).all(1)&(d[:,10]<k)]
 aud.append([str(mon),len(tr),str(pd.Period(ordinal=int(tr[:,10].max()),freq='M')),use.sum()])
pd.DataFrame(aud,columns='inizio righe ultima previsioni'.split()).to_csv(B/'s11.csv',index=False)
np.save(R/'s11.npy',pred)
src=Path('et186/lettura.cpp').read_text();fns={0:co.load6()}
for bp in [10,50]:
 f=R/f'broker{bp}.cpp';f.write_text(src.replace('scenario==3 ? .001 : 0.',str(bp/10000)))
 so=f.with_suffix('.so')
 subprocess.run(['g++','-std=c++17','-O3','-ffp-contract=off','-fPIC','-shared',str(f),'-o',str(so)],check=True)
 fn=ct.CDLL(str(so)).run_et186;fn.argtypes=fns[0].argtypes;fn.restype=ct.c_int;fns[bp]=fn
rows=[];orders={};curves={};checks=[]
for m in ['TR','USA','EU']:
 z=model.market(m);n=z.n
 buf=(_Fill*(6*n))();arr=np.ctypeslib.as_array(buf)
 plan=np.isin(np.arange(n),z.ix).astype('u1')
 grid=z.q;book=z.book;raw=readq(m,'risk');prebook=broker.Broker(raw,raw['bm'].item())
 with np.load(R/'corrected'/(m+'.npz')) as bars:
    vol=bars['volume'][pd.DatetimeIndex(bars['dates']).get_indexer(z.days)]
 for key in ['E0414','S11']:
    rec=co.recipes[key];t=model.path(m,0,rec.typ)
    ids,w=co.apply(t,pred,rec,output=True)
    for scenario,lag,bps in [('base',0,0),('lag',1,0),('stop10',0,10),('stop50',0,50),('prima_Q',0,0)]:
        z.q,z.book=(raw,prebook) if scenario=='prima_Q' else (grid,book)
        co.load6=lambda:fns[bps]
        _,nav,_,fills=co.compute(z,t,key,0,ids,w,2*lag,np.zeros(n,np.int32),plan,buf,arr)
        z.q,z.book=grid,book
        label=m+'_'+key+'_'+scenario
        orders[label]=fills;curves[label]=nav
        if scenario in ('base','lag'):
            ck=co.check(z,key,0,2*lag,fills,nav,None)
            x=m+'_'+key+('_tutto_1' if lag else '_base')
            assert np.array_equal(fills,old[x]) and np.array_equal(nav,ref[x])
            i=fills['day'];j=fills['id']
            bad=(~(vol[i,j]>0)).sum();st=fills['stop']>0
            assert np.all((grid['O'][i[st],j[st]]<=fills['price'][st])|(grid['L'][i[st],j[st]]<=fills['price'][st]))
            checks.append([m,key,scenario,n,len(fills),sum(st),bad,*ck[1:4]])
        for start,count in [(0,82),(z.days.searchsorted('2024-01-01'),34)]:
            v=nav[start:];years=(z.days[-1]-z.days[start]).days/365.2425
            c=100*((v[-1]/v[0])**(1/years)-1);dd=100*(1-v/np.maximum.accumulate(v)).max()
            ff=fills[fills['day']>=start]
            rows.append([m,key,scenario,count,c,dd,v[0],v[-1],len(ff),sum(ff['stop'].astype(int)),sum(ff['fee'])])
    print(m,key,'verificato',flush=True)
out=pd.DataFrame(rows,columns='area modello scenario mesi CAGR DD iniziale finale ordini stop costi'.split())
out.to_csv(B/'conti.csv',index=False)
pd.DataFrame(checks,columns='area modello scenario giorni ordini stop volume_assente err_nav err_costo err_prezzo'.split()).to_csv(B/'check.csv',index=False)
np.savez_compressed(B/'nav.npz',**curves);np.savez_compressed(B/'ordini.npz',**orders)
print(out.pivot(index=['area','modello','mesi'],columns='scenario',values='CAGR').round(3))
