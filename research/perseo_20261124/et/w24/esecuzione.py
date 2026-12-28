"""W24B. Riuso dei segnali W24. Dimensionamento agli ultimi prezzi di chiusura noti."""
import os,sys,inspect
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W21'))
from layers21 import *
import layers21 as L
dest=root/'W24/privato'
s=inspect.getsource(conto.simula)
s=s[:s.index('    if np.shape(dist)')]+s[s.index('    cash=10000.'):]
def subst(src,old,new):
 assert src.count(old)==1
 return src.replace(old,new)
s=subst(s,'    cash=10000.','    cash=10000.\n    shortage=missing=0')
s=subst(s,'                target={j:floor(.95*val*desired[j]/op[k,j]) for j in union}', '''                if not all(np.isfinite(pc[k,j]) and pc[k,j]>0 and available[k,j] for j in union):
                    raise AssertionError('riferimento mancante dopo il controllo')
                prev=cash+sum(qty*pc[k,j] for j,qty in pos.items())
                target={j:floor(.95*prev*desired[j]/pc[k,j]) for j in union}''')
s=subst(s,'        if reb and all(obs', '''        if reb and any(not(np.isfinite(pc[k,j]) and pc[k,j]>0 and available[k,j]) for j in pos.keys()|tar.keys()):
            reb=False
            missing+=1
        if reb and all(obs''')
s=subst(s,'                if abs(delta*px)<=', '''                if delta>0:
                    can=max(0,floor((cash-1.)/((1.+rate)*px)))
                    if can<delta:
                        shortage+=1
                        delta=can
                if abs(delta*px)<=''')
s=subst(s,'return nav,np.array(records,dtype=FILL),blocked','return nav,np.array(records,dtype=FILL),blocked,shortage,missing')
env=dict(conto.__dict__);exec(s,env);pre=env['simula']
stress.update(costi=(0,30,10,0.),prima=(0,15,10,0.),volume=(0,15,10,.01))
def batch(g):
 rows=[]
 for m in M:
  with np.load(dest/f'dist_{g}.npz') as ar:conto.carica(m)['dist']=ar[m]
  with np.load(dest/f'{g}_{m}.npz') as ar:
   d=pd.DatetimeIndex(ar['dates']);start=int(ar['start']);end=len(d)-1;mo=ar['month']
   out=dict(dates=d.values,month=mo,start=start)
   years=(d[end]-d[start]).days/365.2425
   plans={}
   keep=U[f'{g}_{m}_B']
   for key in ['D_I','XD101_I','P','R']:
    plans[key]=tuple(np.pad(ar[key+'_'+k],[(start,1)]+[(0,0)]*(ar[key+'_'+k].ndim-1)) for k in ['ids','w','mode','stopcode','cap','shock','gate'])
    assert not plans[key][-1].any()
   for k,v in [('DB','D_I'),('XB','XD101_I')]:
    pl=plans[v];w=band(pl[0],pl[1],np.full(len(d),.05),start)
    assert (w.sum(1)<=pl[1].sum(1)+1.e-10).all()
    plans[k]=(pl[0],w,*pl[2:]);out[k+'_w']=w[start:end]
   env['available']=valid[m]
   for k,pl in plans.items():
    ids,w,mode,br,cap,shock,gate=pl
    ds=Distance(m,br,gate)
    for sc,(lag,bp,slip,volume) in stress.items():
     lab=k+('' if sc=='base' else '_'+sc)
     short=miss=0
     if sc in ('prima','volume'):
      v,f,lim,short,miss=pre(m,ids,w,mode,ds,cap,start,end,lag=lag,bp=bp,slip=slip,volume=volume,intere=1,shock=shock)
      er,cash=C.check(m,start,end,v,f,ds,1,lag,bp,slip,volume,m=='TR')
      c=start+mo[17]
      v2,f2,*_=pre(m,ids,w,mode,ds,cap,start,c,lag=lag,bp=bp,slip=slip,volume=volume,intere=1,shock=shock)
      np.testing.assert_array_equal(v2,v[:len(v2)]);np.testing.assert_array_equal(f2,f[f['day']<c])
     else:
      v,f,lim,er,cash=run(m,pl,start,end,sc,True)
      if k not in ['DB','XB']:
       np.testing.assert_array_equal(v,ar[lab]);np.testing.assert_array_equal(f,ar[lab+'_ord'])
     assert keep[f['id']].all()
     out[lab]=v;out[lab+'_ord']=f
     r=v[1:]/v[:-1]-1;dd=(v/np.maximum.accumulate(v)-1).min();vy=v[mo[[0,12,24,34]]]
     buys=f[f['qty']>0];i,j=buys['day'],buys['id'];sz=buys['qty'];vv=vol[m][i,j];med=conto.griglia(m,m=='TR')[5][i,j]
     rows.append([g,m,sc,k,100*((v[-1]/10000)**(1/years)-1),100*dd,v[-1],np.sqrt(252)*r.mean()/r.std(ddof=1),100*np.sqrt(252)*r.std(ddof=1),len(f),f['stop'].sum(),f['fee'].sum(),lim,er,cash,*list(100*(vy[1:]/vy[:-1]-1)),short,miss,len(sz),sum(~(vv>0)),sum((vv>0)&(sz>vv)),sum((med>0)&(sz>med)),sum((med>0)&(sz>.01*med+1.e-9)),sum(sz*buys['price']+buys['fee']),100*((v[mo[24]]/10000)**(365.2425/(d[start+mo[24]]-d[start]).days)-1)])
   np.savez_compressed(dest/f'ex_{g}_{m}.npz',**out)
 return rows
if __name__=='__main__':
 assert __debug__
 valid={};vol={}
 for m in M:
  _,_,pc,_,_,_,_=conto.griglia(m,m=='TR')
  if m=='TR':
   with np.load(root/'conto_TR/barre.npz') as r:
    op,lo,hi,close,volume,div,sp,obs=np.moveaxis(r['raw'],2,0)
    vol[m]=volume
    ok=(obs==1)&(volume>0)&(lo>0)&(hi>=lo)&(close>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
    prev=pd.DataFrame(np.where(ok,close,np.nan)).ffill().shift().values
    valid[m]=np.isfinite(prev)&(prev>0)
    ix=valid[m]&np.isfinite(pc)&(pc>0)
    np.testing.assert_allclose(pc[ix],prev[ix],atol=1.e-7,rtol=0.)
    print(m,'riferimenti verificati sulle chiusure anteriori valide',ix.sum(),flush=True)
  else:
   with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as r:
    t=pd.DatetimeIndex(r['dates']).get_indexer(pd.DatetimeIndex(conto.carica(m)['dates']))
    prev=pd.DataFrame(r['close']).ffill().shift().values[t]
    vol[m]=r['volume'][t]
    valid[m]=np.isfinite(prev)&(prev>0)
    np.testing.assert_allclose(pc[:,:-2][valid[m]],prev[valid[m]])
 with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
  result=pool.map(batch,groups,chunksize=1)
 cols='gruppo area scenario metodo CAGR maxDD saldo Sharpe vol ordini stop costi limitati erroreNAV cassaMin anno24 anno25 anno26 ridotti_cassa rinvii acquisti volume_assente oltre_volume oltre_mediana oltre_uno esborso senza2026'
 df=pd.DataFrame(sum(result,[]),columns=cols.split())
 df.to_csv(dest/'esecuzione.csv',index=False,float_format='%.15g')
 print(len(df),'conti, max errore NAV',df.erroreNAV.max(), 'minimo cassa',df.cassaMin.min())
 print('riduzioni di cassa',df.ridotti_cassa.sum(),'rinvii per chiusura mancante',df.rinvii.sum())
