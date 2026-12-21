"""Riscontro dei conti, previsione e stabilità del segnale sulle 34 mensilità dal 2024."""
from comune import *
from blocchi import resample
def parita():
 a,r,m=openall()
 assert np.max(abs(a[:,:,:,0]-np.expm1(a[:,:,:,C:].sum(-1)/Y)))<1e-10
 assert np.max(abs(a[:,:,:,0]-np.expm1(np.log(a[:,:,:,8]/a[:,:,:,7])/Y)))<1e-10
 ids={(mm,int(rr)):j for j,(mm,rr) in enumerate(zip(m,r))}
 out=[]
 for arch,f,reg,ins in [('et182','conti','name',s['aliases']),('et183','nav_locali','regola',{k:k for k in K})]:
  path=root/'et182/out/conti.csv.gz' if arch=='et182' else root/'et183/nav_locali.csv.gz'
  z=pd.read_csv(path,usecols=[reg,'market','r','scenario','cagr','dd','orders','stops'])
  for code,g in z.groupby(reg):
   if code not in ins:continue
   v=a[idc(ins[code])][[ids[key] for key in zip(g.market,g.r)],g.scenario.map(SC.index).values,:4]
   err=np.max(abs(g[['cagr','dd','orders','stops']].to_numpy()-v),axis=0)
   assert max(err)<1e-9,(code,err)
   out.append([arch,code,ins[code],len(g),*err])
 q=pd.DataFrame(out,columns='origine regola codice conti errCAGR errDD errOrdini errStop'.split())
 save(q,'parita.csv')
 print('Parità',q.groupby('origine').conti.sum().to_dict(),q.errCAGR.max())
def forecast():
 z=np.load(W/'segnali_valid.npz');x=z['y'][:-1]; assert np.array_equal(z['r'][:-1],valid)
 cols='mese win gain p v'.split()
 rows=[];test=[]
 w=resample(34,6)
 for j,typ in enumerate(s['pred']):
  for h,area in enumerate(M):
   q=x[:,j].reshape(-1,14)
   d=q[(q[:,11]==h)&(q[:,9]>=pd.Period('2024-01','M').ordinal)]
   d=pd.DataFrame(d[:,[9,6,7,12,13]],columns=cols)
   n=len(d);nfo=d.p.notna().sum()
   b=d.dropna().copy()
   b['P']=b.p>.5;b['V']=b.v>0;b['C']=b.P&b.V
   b['hit0']=1-b.win;b['hitP']=np.where(b.P,b.win,1-b.win);b['hitC']=np.where(b.C,b.win,1-b.win)
   b['Brier']=(b.win-b.p)**2;b['B0']=(b.win-.5)**2
   b['MSE']=(b.gain-b.v)**2;b['M0']=b.gain**2
   b['netV']=np.where(abs(b.gain)<=1e-12,.5,(b.V==(b.gain>0)).astype(float))
   b['Bdiff']=b.B0-b.Brier;b['Mdiff']=b.M0-b.MSE;b['Pdiff']=b.hitP-b.hit0;b['Cdiff']=b.hitC-b.hit0
   rows.append([typ,area,n,nfo,len(b),b.P.sum(),b.V.sum(),b.C.sum(),*b[['hit0','hitP','hitC','netV','Brier','B0','MSE','M0']].mean(),1-b.MSE.mean()/b.M0.mean(),b[b.C].gain.mean()])
   grouped=b.groupby('mese')
   counts=grouped.size().values
   assert len(counts)==34
   for v in ['Bdiff','Mdiff','Pdiff','Cdiff']:
    mean=(w@grouped[v].sum().values)/(w@counts)
    test.append([typ,area,v,mean[0],*np.quantile(mean[1:],[.025,.975])])
 out=pd.DataFrame(rows,columns='selettore area possibili previsioni valide P V C hitFav hitP hitC hitVnet brier brier0 mseV mse0 riduzioneMSE vantaggioC'.split())
 em=pd.read_csv(root/'et182/out/previsione.csv').query("split=='valid'").set_index('market')
 for c in ['brier','mseV','mse0','hitFav','hitP','hitC','hitVnet']:
  assert np.max(abs(em[c]-out.query("selettore=='D'").set_index('area')[c]))<1e-10
 save(out,'previsioni.csv')
 save(pd.DataFrame(test,columns='selettore area metrica guadagno lo hi'.split()),'previsioni_blocchi.csv')
def checks():
 a=pd.read_csv(O/'appaiati.csv');b=pd.read_csv(O/'coppie.csv')
 j=b.merge(a,on=['area','contrasto'],validate='many_to_one')
 assert len(j)==3312 and abs(j.diffMed-j.delta).max()<1e-10
 x=pd.read_csv(O/'layer_verifica.csv');y=pd.read_csv(O/'test_layer.csv');h=y.merge(x,on=['area','contrasto'],validate='many_to_one')
 assert len(h)==504 and abs(h.diffMed-h.delta).max()<1e-10
 print('Verifica simultanea e dati di conto',len(j),len(h))
if __name__=='__main__':parita();forecast();checks()
