"""Vincoli di negoziazione sul riferimento storico. Nessun prezzo del book successivo è usato nel test."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'W24'))
from esecuzione import *
dst=root/'W25/privato'
# Cap giornaliero lordo (acquisti + vendite + stop). Le uscite parziali hanno priorità.
s=subst(s,'    pos={};','    queue=set(); partial=delayed=missed=0; pos={};')
s=subst(s,'        tar={}', '''        used={}
        def remaining(j):
            return max(0,floor(volume*med[k,j])-used.get(j,0)) if np.isfinite(med[k,j]) else 0
        tar={}''')
s=subst(s,'        reb=force or', '''        for j in queue:tar.pop(j,None)
        reb=bool(queue) or force or''')
s=subst(s,'            for j in union:\n                old=', '''            sold_late=False
            for j in union:
                old=''')
s=subst(s,'                if abs(delta*px)<=', '''                if delta<0 and -delta>remaining(j):
                    delta=-remaining(j)
                    partial+=1
                    sold_late=True
                used[j]=used.get(j,0)+abs(delta)
                if abs(delta*px)<=''')
s=subst(s,'            force=False','''            queue.intersection_update(pos)
            force=sold_late''')
s=subst(s,'            if not obs[k,j]:continue','            if j in queue or not obs[k,j]:continue')
s=subst(s,'            num=pos.pop(j)\n            fee=1.+num*px*rate\n            records.append((k,j,-num,px,fee,1))\n            cash+=num*px-fee','''            num=min(pos[j],remaining(j))
            if num<pos[j]:
                queue.add(j)
                delayed+=1
            if num>0:
                fee=1.+num*px*rate
                records.append((k,j,-num,px,fee,1))
                cash+=num*px-fee
                pos[j]-=num
                if pos[j]==0:del pos[j]''')
s=subst(s,'blocked,shortage,missing','blocked,shortage,missing,partial,delayed,len(queue)')
ev=dict(conto.__dict__);exec(s,ev);both=ev['simula']
def one(g):
 rows=[]
 for m in M:
  with np.load(dst/f'dist_{g}.npz') as ar:conto.carica(m)['dist']=ar[m]
  with np.load(dst/f'conti_{g}_{m}.npz') as a:
   d=pd.DatetimeIndex(a['dates']);start=int(a['start']);end=len(d)-1;mo=a['mo']
   md=conto.griglia(m,m=='TR')[5];ev['available']=valid[m];env['available']=valid[m]
   out={}
   for k in ['D','XB','R']:
    ids,w,mode,br,cap,shock,gate=[np.pad(a[k+'_'+j],[(start,1)]+[(0,0)]*(a[k+'_'+j].ndim-1)) for j in ['ids','w','mode','br','cap','shock','gate']]
    ds=Distance(m,br,gate)
    for sc,lag,fn in [('bidirezionale',0,both),('soliacquisti_lag',1,pre),('bidirezionale_lag',1,both)]:
     def go(e):return fn(m,ids,w,mode,ds,cap,start,e,lag=lag,bp=15,slip=10,volume=.01,intere=1,shock=shock)
     v,f,lim,sh,miss,*info=go(end)
     u,o,*_=go(start+mo[24])
     np.testing.assert_array_equal(v[:len(u)],u);np.testing.assert_array_equal(f[f['day']<start+mo[24]],o)
     err,cash=C.check(m,start,end,v,f,ds,1,lag,15,10,.01,m=='TR')
     if fn==both:
      code=f['day'].astype(int)*10000+f['id'];un,ix=np.unique(code,return_inverse=True)
      assert (np.bincount(ix,abs(f['qty']))<=md[un//10000,un%10000]*.01+1e-8).all()
     assert U[f'{g}_{m}_B'][f['id']].all()
     name=k+'_'+sc;out[name]=v;out[name+'_ord']=f
     yr=(d[end]-d[start]).days/365.2425
     rows.append([g,m,sc,k,len(f),err,cash,lim,sh,miss,*(info or [0]*3),100*((v[-1]/10000)**(1/yr)-1),100*((v[mo[24]]/10000)**(365.2425/(d[start+mo[24]]-d[start]).days)-1),100*(v[-1]/v[mo[24]]-1),100*((v/np.maximum.accumulate(v)).min()-1)])
   np.savez_compressed(dst/f'uscite_{g}_{m}.npz',**out)
 return rows
if __name__=='__main__':
 valid={}
 for m in M:
  pc=conto.griglia(m,m=='TR')[2]
  valid[m]=np.isfinite(pc)&(pc>0)
 with mp.get_context('fork').Pool(3) as pool:rs=pool.map(one,groups,chunksize=1)
 df=pd.DataFrame(sum(rs,[]),columns='g area sc k ordini errore cassa limitati ridotti mancanti parziali stop_rinviati pendenti CAGR prima nel26 dd'.split())
 df.to_csv(dst/'stress.csv',index=False)
 print(df.describe(),flush=True)
