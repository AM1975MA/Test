"""Esplorazione dopo l'esito principale. Lanciare nella radice di replica con tmp186 già ricostruita."""
import esegui as sim
from esegui import *
D6=ROOT/'extra186';D6.mkdir(exist_ok=True)
K=['S','X','X_R','X_O'];rs=np.r_[VAL,0]
def supplement():
 setup();load6()
 sim.masks={m:np.load(W/f'mask_{m}.npy') for m in M}
 ref0=np.load(T/'conti.npz')['y']
 rows=[];aud=[]
 for mi,m in enumerate(M):
  z=market(m);data=prepare(m);p=data.plan
  wk=z.days.to_period('W-SUN')
  first=np.r_[False,wk[1:]!=wk[:-1]]
  ev=pd.read_csv(O/f'calendario_{m}.csv');calendar=ev.k[ev.primario].to_numpy()
  ix=z.months[24];end=z.n-1
  assert np.all(np.isin(np.flatnonzero(first[ix:end])+ix,calendar))
  nr=first[ix:end].sum();ne=len(data.extra)
  flows=[];acts=[];nav=[];conti=[]
  for r in rs:
   t=path(m,r,'NO_CLUSTER');ids,w=targets(t,data.w[r,0])
   navi=[];acti=[];tests=[]
   for i,key in enumerate(K):
    base={'S':'W','X':'W','X_R':'RISCHIO','X_O':'OCCASIONE'}[key]
    alert=data.acts[base][r].copy()
    alert[~first if key=='S' else (p!=0)]=0
    scens=[]
    for sc in range(4):
     x,ac,f,s=launch(z,t,ids,w,'DIN',sc,alert,p,r,base,True);s[1]=key;aud.append(s)
     days=np.flatnonzero(ac);orig=days-sc//2
     assert np.all(first[orig])
     if key!='S':assert not p[orig].any()
     if not sc:
      navi.append(x['nav'][ix:]);acti.append(ac[ix:end])
     f['mod']=i;flows.append((sc,f))
     scens.append([*metrics(t,x,False),len(days),np.count_nonzero(ac<0),np.count_nonzero(ac>0),np.count_nonzero(p[orig]==0),np.sum(x['orders'][days]>0)])
    tests.append(scens)
   nav.append(navi);acts.append(acti);conti.append(tests)
  out=np.array(conti)
  np.savez_compressed(D6/f'diagnosi_{m}.npz',conti=out,nav=nav,attivita=acts,regole=K,r=rs,ordini=np.concatenate([f for _,f in flows]),scenario=np.repeat([sc for sc,_ in flows],[len(f) for _,f in flows]))
  for ph,sel in [('verifica',np.arange(90)),('catalogo',np.array([90]))]:
   b=ref0[rs[sel],mi]
   for i,key in enumerate(K):
    good=(out[sel,i,:,10]-b[:,CID('UNICA'),:,10]<=.010000000001).all(1)
    for rk in (['DIN','M'] if key=='S' else ['DIN']):
     for sc,code in enumerate(SC):
      x=out[sel,i,sc];refy=b[:,CID(rk),sc];dif=x[:,9]-refy[:,9]
      rows.append([ph,m,key,rk,code,nr if key=='S' else ne,len(x),np.median(x[:,9]),np.median(x[:,9])-np.median(refy[:,9]),np.median(dif),(dif>1.e-12).sum(),np.quantile(x[:,10],.90),good.sum(),np.median(x[:,11]),np.median(x[:,75]),*x[:,75:].sum(0)])
  print(m,nr,ne,flush=True)
 a=pd.DataFrame(aud,columns='area regola scenario ordini nav fee px cash quote'.split())
 a.groupby(['area','regola','scenario']).agg(conti=('ordini','size'),ordini=('ordini','sum'),errNAV=('nav','max'),errFee=('fee','max'),errPx=('px','max'),cassa=('cash','min'),quote=('quote','min')).reset_index().to_csv(D6/'audit.csv',index=False,float_format='%.13g')
 pd.DataFrame(rows,columns='fase area regola riferimento scenario date conti cagr diffMed medDiff vince dd90 entro4 ordini medAzioni azioni difese occasioni fuoriPiano conOrdini'.split()).to_csv(D6/'calendari.csv',index=False,float_format='%.13g')
if __name__=='__main__':supplement()
