from comune import *
res=[]
for m in ('TR','USA','EU'):
 e=area(m,False)
 for g in groups:
  book=state(e,g)
  for model in ('Z','I150'):
   for sc in scens:
    y,o,t=run(e,model,sc)
    err=exact(y,o,book,sc+model)
    *_,diff=audit(e,o,y)
    res.append(dict(area=m,gruppo=g,modello=model,scenario=sc,stati=len(y),eseguiti=len(o),scarto_nav=err,scarto_contabile=diff))
 del e
a=pd.DataFrame(res)
a.to_csv(P/'controlli.csv',index=False)
b=a.groupby('area').agg(percorsi=('area','size'),stati=('stati','sum'),eseguiti=('eseguiti','sum'),errore_max=('scarto_nav','max'),ricostruzione=('scarto_contabile','max'))
b.to_csv(out/'controlli.csv');print(b)
