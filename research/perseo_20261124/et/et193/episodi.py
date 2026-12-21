"""Omissioni con riesecuzione e, separatamente, contributi mensili a percorso invariato."""
from analisi import *
agg=[];dates=[];cats=[];contrib=[]
for m in areas:
 a=pd.read_csv(T/f'episodi_{m}.csv')
 z=np.load(T/f'X_{m}.npz');g=z['y'][:,0,9]
 assert np.allclose(g[a.j]-a.cagr,a.effetto,atol=e,rtol=0)
 y=load(m,34)[0][:,:,0,41:75]
 mesi=z['giorni'][z['mesi'][-35:-1]]
 for gr,q in list(groups.items())[:2]:
  ids=np.arange(91)[q]
  for i,b in pairs+[(5,0),(3,0),(8,0)]:
   rel=y[q,i]-y[q,b];tot=rel.sum(1)
   for k,d in enumerate(mesi):
    left=tot-rel[:,k]
    contrib.append([m,gr,labels[i],labels[b],d[:7],np.median(np.expm1(rel[:,k])),np.median(np.expm1(left)),(left>e).sum(),((rel.argmax(1)==k)&(rel[:,k]>e)).sum()])
  sub=a[a.j.isin(ids)]
  if gr=='catalogo':cats.append(sub.drop(columns=['r','j','ordini','costi']))
  for tipo in ['O_7','difese','tutti']:
   v=sub if tipo=='tutti' else sub[sub.tipo==tipo]
   if tipo!='tutti' and gr=='panieri':
    for (ini,fin),t in v.groupby(['inizio','fine']):
     dates.append([m,tipo,ini,fin,len(t),t.effetto.median(),(t.effetto>e).sum(),(t.effetto<-e).sum()])
   for ref in 'ABCU':
    col='contro'+ref
    mn=v.groupby('j')[col].min()
    agg.append([m,gr,tipo,ref,len(ids),len(mn),len(v),v.inizio.nunique(),len(v[['inizio','fine']].drop_duplicates()),(v.effetto>e).sum(),(v.effetto<-e).sum(),v.effetto.max(),mn.min(),mn.median(),(mn>e).sum(),(mn>=-e).sum()])
save(pd.DataFrame(agg,columns='area gruppo tipo ref conti esposti omissioni inizi intervalli utili dannosi contributoMax minimo medianaMin sopra almenoPari'.split()),'episodi.csv')
save(pd.DataFrame(dates,columns='area tipo inizio fine panieri contributoMediano utili dannosi'.split()),'date.csv')
save(pd.concat(cats),'omissioni_cataloghi.csv')
save(pd.DataFrame(contrib,columns='area gruppo nome ref mese contributo senzaMese vinceSenza migliore'.split()),'mesi.csv')
