from esegui import D,T,O,np,pd,models,scenarios
groups={'catalogo':slice(90,91),'panieri':slice(90),'40':slice(30),'60':slice(30,60),'80':slice(60,90)}
eps=1e-12
def export(name,cols,a):
 pd.DataFrame(a,columns=cols.split()).to_csv(O/(name+'.csv'),index=False,float_format='%.12g')
def main():
 allv=[];filters=[];pairs=[];priv=[];mo=[]
 for name in ['base','lungo','piccolo','grande','grezzo','capienza']:
  z=np.load(T/(name+'.npz'));n=z['nav'];d=pd.DatetimeIndex(z['dates']);start=int(z['start']);months=z['mesi'];m=months[months>=start]
  v=n[...,start:];ln=np.diff(np.log(n[...,m]),axis=-1);r=np.expm1(ln)
  g=(v[...,-1]/v[...,0])**(365.2425/(d[-1]-d[start]).days)-1
  dd=1-(v/np.maximum.accumulate(v,-1)).min(-1)
  a=np.sqrt(12)*r.mean(-1);sh=a/r.std(-1,ddof=1);so=a/np.sqrt((np.minimum(0,r)**2).mean(-1))
  assert np.isfinite(so).all()
  info=z['info'];metrics=np.concatenate([np.stack([g,dd,sh,so,v[...,-1],r.min(-1)],-1),info],-1)
  for b in [1,2]:
   if name=='base':
    for k,j in enumerate(m[:-1]):
     mo.append([models[b],str(d[j])[:7],*r[90,[0,b],0,k],np.expm1(ln[90,b,0,k]-ln[90,0,0,k])])
  for group,sl in groups.items():
   med=np.median(metrics[sl],0)
   for b,k in enumerate(models):
    for j,s in enumerate(scenarios):allv.append([name,group,k,s,*med[b,j]])
   for b,p in [(1,0),(2,0),(2,1)]:
    dg=g[sl,b]-g[sl,p];dr=dd[sl,b]-dd[sl,p];x=ln[sl,b,0]-ln[sl,p,0]
    net1=np.expm1(x.sum(-1)-np.maximum(x.max(-1),0))
    net3=np.expm1(x.sum(-1)-np.maximum(np.sort(x,axis=-1)[:,-3:],0.).sum(-1))
    pairs.append([name,group,models[b],models[p],len(x),med[b,0,0]-med[p,0,0],*np.median(dg,0),np.median(dr[:,0]),np.median(dr.max(-1)),np.median(net1),np.median(net3),sum(dg[:,0]>eps),sum(dr[:,0]<-eps),sum((dg[:,0]>eps)&(dr[:,0]<-eps)),sum((dg.min(-1)>eps)),sum(net3>eps)])
    if p:continue
    ff=g[sl,b,0]-g[sl,3,0];parent=g[sl,b,0]-g[sl,0 if b==1 else 4,0]
    ok=np.stack([dg[:,0]>=.01-eps,ff>=-eps,dr.max(-1)<=.01+eps,dg[:,1:].min(-1)>=-eps,net3>eps,parent>eps],1)
    filters.append([name,group,models[b],len(x),*ok.sum(0),ok.all(1).sum(),*np.median(np.column_stack([dg[:,0],ff,dr.max(-1),dg[:,1:].min(-1),net3,parent]),0)])
    if group in ('catalogo','panieri'):
     for j,u in enumerate(z['r'][sl]):priv.append([name,u,models[b],*dg[j],*dr[j],net1[j],net3[j],ff[j],parent[j],int(ok[j].all())])
 export('metriche','caso gruppo modello scenario cagr calo sharpe sortino finale mesePeggiore ordini stop rientri costi interventi giorniOrdini cassaMedia acquistiRidotti obiettiviVuotiOTagli rinvii erroreNAV',allv)
 export('filtri','caso gruppo modello n punto F7 rischio stress treMesi genitore passa deltaU deltaF7 caloExtraMinoreFavore minStress residuo deltaGenitore',filters)
 export('confronti','caso gruppo modello contro n diffMediane base costo ritardo congiunto calo peggiorDeltaCalo senza1 senza3 vince menoCalo entrambi vinceSempre positivoSenza3',pairs)
 export('mesi','modello mese UNICA candidato relativo',mo)
 pd.DataFrame(priv,columns='caso replica modello base costo ritardo congiunto ddBase ddCosto ddRitardo ddCongiunto senza1 senza3 deltaF7 deltaGenitore passa'.split()).to_csv(T/'appaiati.csv',index=False,float_format='%.12g')
if __name__=='__main__':main()
