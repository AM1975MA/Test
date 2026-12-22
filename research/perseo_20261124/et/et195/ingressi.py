from base195 import *
from collections import Counter
import hashlib
def run():
 stats=[];sectorsOut=[];byid=[];detail=[];aud=[]
 for m in areas:
  z=np.load(T/f'conti_{m}.npz');a=np.load(T/f'ordini_{m}.npz')
  check=a['check'];sizes=a['sizes'];ptr=z['pointers'];dates=z['dates'];ix=z['ix'];start=z['mesi'][24]
  aud.append([m,len(sizes)*4,sizes.sum(),*check[:,1:4].max(0),*check[:,4:].min(0),hashlib.sha256(a['nav'].tobytes()).hexdigest()])
  dc=map195(m);tags=dc.set_index('ticker').settore.to_dict();codes=np.array([*dc.ticker,'CASH'])
  if m=='TR':titles=pd.read_csv(R/'inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin').product_name.to_dict()
  else:titles={}
  f=a['fills'];pos=np.r_[0,sizes.ravel().cumsum()]
  @__import__('functools').lru_cache(None)
  def buys(r):
   g=f[pos[4*r]:pos[4*r+1]];g=g[g['qty']>0]
   return set(zip(np.searchsorted(ix,g['day'],side='right')-1,g['id']))
  b=np.load(T/f'features_{m}.npz');d=b['std'];p=b['pair'];cash=len(dc)
  for h,s in enumerate(sectors):
   l=b['hs'].tolist().index(h) if h in b['hs'] else 0
   omit=np.r_[drop(m,s),False]
   for tag,arr,models in [('D',d,[0,1,3]),('N',p,[2])]:
    origin=arr[:91];now=arr[l*91:l*91+91]
    same=(np.sort(origin)==np.sort(now)).all(2)
    for group,sl in gr.items():
     subset=np.zeros(same.shape,bool);subset[sl,ix>=start]=True
     direct=subset & omit[origin].any(2)
     change=subset & ~same
     assert not (direct&same).any()
     for k in models:
      key=[m,s,group,names[k]];new=Counter();orders=Counter();unique=set();repl=0;ordr=0
      for j,e in zip(*np.where(change)):
       newpair=now[j,e];oldpair=origin[j,e];unique.add(tuple(sorted(newpair)))
       for v in set(newpair)-set(oldpair)-{cash}:
        code=codes[v];trade=int((e,v) in buys(ptr[h,j,k]))
        new[code]+=1;orders[code]+=trade
        if direct[j,e]:repl+=1;ordr+=trade
        if m=='TR' and h==1:
         detail.append([*key,idx[j],str(dates[ix[e]])[:10],int(direct[j,e]),*codes[oldpair],*codes[newpair],code,titles.get(code,code),tags[code],trade])
      stats.append([*key,subset.sum(),(subset&(now<cash).all(2)).sum(),change.sum(),direct.sum(),len(unique),sum(new.values()),sum(orders.values()),repl,ordr])
      sec=Counter();ac=Counter()
      for c,num in new.most_common():
       sec[tags[c]]+=num;ac[tags[c]]+=orders[c]
       byid.append([*key,c,titles.get(c,c),tags[c],num,orders[c]])
      for c,num in sec.most_common():sectorsOut.append([*key,c,num,ac[c]])
  del f
 cols='area esclusione gruppo modello '
 save('sostituzioni',cols+'piani completi cambi diretti coppieDistinte ingressi conAcquisto ingressiDiretti acquistatiDiretti',stats)
 save('settori',cols+'settore ingressi conAcquisto',sectorsOut)
 save('ingressi',cols+'ticker nome settore ingressi conAcquisto',byid,T)
 save('TR_metalli',cols+'replica giorno diretto primaA primaB dopoA dopoB ticker nome settore acquisto',detail,T)
 save('audit','area percorsi eseguiti erroreNAV erroreFee errorePrezzo minCassa minQuote hashNAV',aud)
if __name__=='__main__':run()
