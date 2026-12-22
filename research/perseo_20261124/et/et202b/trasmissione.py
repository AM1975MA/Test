"""Esplorazione aggiuntiva. Come si sovrappongono i primi dieci del mese e i titolari?"""
from analisi import *
def main():
 rows=[];priv=[];sumrows=[]
 for m in ['TR','EU','USA']:
  l=np.load(T/f'lista_{m}.npz');mask=l['mask'];tick=l['tickers'];d=pd.DatetimeIndex(l['dates'])
  c=np.load(T/f'coppie_{m}_0.npz');ix=c['ix']
  r=np.load(f'tmp201/riduzione_{m}.npz');k0=d.get_indexer(r['dates']);assert (k0>=0).all()
  for a,v in enumerate(variants):
   top=[]
   for k,raw in zip(k0,r['rankings']):
    ids=np.flatnonzero((raw>=0)&mask[a,k]);ids=ids[np.argsort(raw[ids])][:10];top.append(ids)
    if m=='TR':
     for i,j in enumerate(ids):priv.append([v,d[k].date(),i+1,raw[j]+1,tick[j]])
   for typ in ['D','N']:
    plans=c[typ][90+91*a,:,:2].astype(int)
    baseline=c[typ][90,:,:2].astype(int)
    for h,k in enumerate(ix):
     if k<k0[0]:continue
     o=np.searchsorted(k0,k,side='right')-1
     assert d[k].month==d[k0[o]].month
     yes=np.isin(plans[h],top[o]);change=~np.isin(plans[h],baseline[h])
     rows.append([m,v,typ,d[k].date(),d[k0[o]].date(),len(top[o]),sum(yes),sum(change),sum(change&yes)])
 f=pd.DataFrame(rows,columns='area lista tipo data prima ammessi in10 sostituiti nuovi10'.split())
 f.to_csv(O/'trasmissione.csv',index=False)
 for (m,v,t),g in f.groupby(['area','lista','tipo']):
  sumrows.append([m,v,t,len(g),sum(g.in10>0),sum(g.in10==2),sum(g.in10),sum(g.sostituiti),sum(g.nuovi10)])
 export('incrocio',sumrows,'area lista tipo piani almenoUno entrambi titolari10 sostituiti nuovi10')
 export('dieci_TR',priv,'lista prima posto originale ISIN',T)
if __name__=='__main__':main()
